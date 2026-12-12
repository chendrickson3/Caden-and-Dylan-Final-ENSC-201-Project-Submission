###############################################
# Programmer: Caden Hendrickson and Dylan Marozzo
# Class: ENSC 201-03, Fall 2026
# Final Project
# Date: 12/3/2026
#
# Description:
# Detects a possible crash with the accelerometer.
# When detected, the board flashes its LEDs, plays
# a warning sound, and sends an infrared signal.
#
# Notes:
# - The Circuit Playground slide switch turns the monitoring system on or off.
# - Crash detection uses acceleration changes rather than absolute orientation.
# - An active crash alarm repeatedly sends an infrared message until the switch
#   is moved to the off position.
###############################################


import math                 
import time                  
import adafruit_irremote     
import board                 
import pulseio              
from adafruit_circuitplayground import cp  


# Crash detection settings
MPH_TO_MPS = 0.44704                 # Converts mph to meters per second
CRASH_SPEED_DROP_MPH = 10.0          # Sets the speed decrease for a crash
CRASH_WINDOW_SECONDS = 0.25          # Sets the time for the speed decrease
CRASH_ACCELERATION_THRESHOLD = (     # Calculates the crash acceleration threshold
    CRASH_SPEED_DROP_MPH * MPH_TO_MPS / CRASH_WINDOW_SECONDS
)


# IR and alarm settings
IR_MESSAGE = [255, 2, 253, 0]       # Sets the infrared message to send
ALARM_COLOR = (255, 102, 0)          # Sets the alarm LED color to orange
ALARM_PULSE_SECONDS = 0.25           # Sets the time between LED changes
IR_REPEAT_DELAY_SECONDS = 0.005      # Sets the delay between alarm loops
BEEP_FREQUENCY = 880                 # Sets the sound frequency in Hertz
BEEP_DURATION_SECONDS = 0.2          # Sets the length of each beep
OFF_LOOP_DELAY_SECONDS = 0.05        # Sets the delay when monitoring or off


def setup_transmitter():  # Sets up the infrared transmitter

    """
    Configure and return the hardware used to transmit infrared messages.

    Returns:
        tuple: A pulse output object and a GenericTransmit encoder.
    """

    pulseout = pulseio.PulseOut(  # Creates the infrared transmitter
        board.IR_TX,              # Selects the infrared transmitting pin
        frequency=56000,          # Sets the transmitting frequency to 56 kHz
        duty_cycle=2**15,         # Sets the duty cycle to approximately 50%
    )

    encoder = adafruit_irremote.GenericTransmit(  # Creates the IR message encoder
        header=[9000, 4500],     # Sets the starting IR pulse pattern
        one=[560, 1700],         # Sets the pulse pattern for binary 1
        zero=[560, 560],         # Sets the pulse pattern for binary 0
        trail=0,                 # Sets the ending pulse length to zero
    )

    cp.pixels.brightness = 0.5   # Sets the LED brightness to 50%

    return pulseout, encoder     # Returns the transmitter and encoder


def read_acceleration(gravity_baseline):  # Reads and calculates acceleration

    """
    Measure acceleration and calculate its change from the gravity baseline.

    Args:
        gravity_baseline (tuple or None): The most recent X, Y, and Z
            acceleration baseline. Pass None before the first reading.

    Returns:
        tuple: The dynamic acceleration magnitude, updated gravity baseline,
            and current monotonic timestamp.
    """

    x, y, z = cp.acceleration    # Reads acceleration in all three directions
    now = time.monotonic()       # Gets the current running time

    if gravity_baseline is None:  # Checks if a baseline has been set
        gravity_baseline = (x, y, z)  # Saves the starting acceleration

    dynamic_x = x - gravity_baseline[0]  # Calculates the X acceleration change
    dynamic_y = y - gravity_baseline[1]  # Calculates the Y acceleration change
    dynamic_z = z - gravity_baseline[2]  # Calculates the Z acceleration change

    dynamic_acceleration = math.sqrt(    # Calculates the total acceleration change
        dynamic_x * dynamic_x           # Squares the X acceleration change
        + dynamic_y * dynamic_y         # Adds the squared Y acceleration change
        + dynamic_z * dynamic_z         # Adds the squared Z acceleration change
    )

    updated_baseline = (                 # Updates the normal acceleration readings
        gravity_baseline[0] * 0.99 + x * 0.01,  # Updates the X baseline
        gravity_baseline[1] * 0.99 + y * 0.01,  # Updates the Y baseline
        gravity_baseline[2] * 0.99 + z * 0.01,  # Updates the Z baseline
    )

    return dynamic_acceleration, updated_baseline, now  # Returns acceleration, baseline, and time


def check_for_crash(dynamic_acceleration):  # Checks if a crash has occurred

    """
    Determine whether measured acceleration indicates a crash.

    Args:
        dynamic_acceleration (float): The acceleration magnitude with gravity
            removed, measured in meters per second squared.

    Returns:
        bool: True when the crash acceleration threshold is reached or exceeded;
            otherwise, False.
    """

    if dynamic_acceleration >= CRASH_ACCELERATION_THRESHOLD:  # Compares acceleration to threshold
        print(                          # Prints the crash detection message
            "Crash detected - acceleration:",  # Displays the crash message
            dynamic_acceleration,       # Displays the measured acceleration
            "m/s^2",                    # Displays the acceleration units
        )
        return True                     # Returns True when a crash is detected

    return False                        # Returns False when no crash is detected


def run_crash_alarm(pulseout, encoder, alarm_phase_on, next_alarm_toggle):  # Runs the crash alarm

    """
    Run one cycle of the crash alarm and infrared transmission.

    Args:
        pulseout (pulseio.PulseOut): The hardware output used for infrared
            transmissions.
        encoder (adafruit_irremote.GenericTransmit): The encoder that converts
            the infrared message into pulse data.
        alarm_phase_on (bool): Whether the alarm LEDs and beep phase are
            currently active.
        next_alarm_toggle (float): The monotonic timestamp for the next phase
            change.

    Returns:
        tuple: The updated alarm phase state and next alarm toggle timestamp.
    """

    now = time.monotonic()              # Gets the current running time
    beep_now = False                    # Sets the beep status to off

    if now >= next_alarm_toggle:        # Checks if it is time to change the alarm
        alarm_phase_on = not alarm_phase_on  # Switches the alarm between on and off
        next_alarm_toggle = now + ALARM_PULSE_SECONDS  # Sets the next alarm change time

        if alarm_phase_on:              # Checks if the alarm should be on
            cp.pixels.fill(ALARM_COLOR) # Turns the LEDs orange
            beep_now = True            # Sets the warning beep to play
        else:                           # Runs when the alarm should be off
            cp.pixels.fill((0, 0, 0))   # Turns off the LEDs

    encoder.transmit(pulseout, IR_MESSAGE)  # Sends the infrared message

    if beep_now:                        # Checks if a beep should play
        cp.play_tone(BEEP_FREQUENCY, BEEP_DURATION_SECONDS)  # Plays the warning sound

    return alarm_phase_on, next_alarm_toggle  # Returns the updated alarm status and timer


def main():  # Runs the main program

    """
    Control the system switch, continuous crash monitoring, and alarm loop.

    This function initializes the infrared transmitter and continuously
    monitors the accelerometer while the Circuit Playground switch is on.
    When a crash is detected, it repeatedly transmits the infrared message
    and activates the visual and audible alarm.
    """

    pulseout, encoder = setup_transmitter()  # Sets up the infrared transmitter

    system_was_on = False              # Tracks whether the system was on
    crash_detected = False             # Tracks whether a crash was detected
    gravity_baseline = None            # Stores the normal acceleration reading
    alarm_phase_on = False             # Tracks whether the alarm LEDs are on
    next_alarm_toggle = 0.0            # Stores the next alarm change time

    while True:                        # Continuously repeats the program

        if not cp.switch:              # Checks if the switch is off
            if system_was_on:          # Checks if the system was previously on
                print("System off")    # Prints that the system is off
                cp.red_led = False     # Turns off the red LED
                cp.pixels.fill((0, 0, 0))  # Turns off the NeoPixel LEDs

            system_was_on = False      # Records that the system is off
            crash_detected = False     # Resets the crash detection status
            gravity_baseline = None    # Resets the acceleration baseline
            alarm_phase_on = False     # Resets the alarm status
            next_alarm_toggle = 0.0    # Resets the alarm timer
            time.sleep(OFF_LOOP_DELAY_SECONDS)  # Waits before checking again
            continue                   # Skips the rest of the loop

        if not system_was_on:          # Checks if the system was just turned on
            print("System on - monitoring for a crash")  # Prints the system status
            print(                     # Prints the transmitter status
                "IR transmitter is on and ready; "  # First part of the message
                "it transmits when a crash is detected"  # Second part of the message
            )
            cp.red_led = True          # Turns on the red LED
            system_was_on = True       # Records that the system is on

        if not crash_detected:         # Checks if a crash has not been detected
            dynamic_acceleration, gravity_baseline, now = read_acceleration(
                gravity_baseline       # Passes the baseline to calculate acceleration
            )

            if check_for_crash(dynamic_acceleration):  # Checks if acceleration indicates a crash
                crash_detected = True  # Records that a crash was detected
                next_alarm_toggle = now  # Sets the alarm starting time

        if crash_detected:             # Checks if a crash has been detected
            alarm_phase_on, next_alarm_toggle = run_crash_alarm(
                pulseout,              # Passes the infrared transmitter
                encoder,               # Passes the infrared encoder
                alarm_phase_on,        # Passes the current alarm status
                next_alarm_toggle,     # Passes the next alarm change time
            )

        delay = IR_REPEAT_DELAY_SECONDS if crash_detected else OFF_LOOP_DELAY_SECONDS  # Selects the loop delay
        time.sleep(delay)              # Pauses the program for the selected time


if __name__ == "__main__":            # Checks if this file is the main program
    main()                             # Starts the main function