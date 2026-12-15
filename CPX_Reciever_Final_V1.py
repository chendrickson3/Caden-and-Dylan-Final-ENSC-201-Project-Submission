##############################################
# Programmer: Caden Hendrickson and Dylan Marozzo
# Class: ENSC 201-03, Fall 2026
# Final Project
# Date: 12/3/2026
#
# Description:
# This program uses the Circuit Playground Express
# to detect changes in infrared (IR) light.
# When an IR signal is detected, the board flashes
# its LEDs and plays a sound. The LEDs and sound
# pulse faster as the IR signal becomes stronger.
# The switch is used to turn the system on and off.
#
# Notes:
# The program measures the surrounding IR light
# to avoid detecting normal background light.
# The system only activates when the IR reading
# increases enough above the background level.
#
##############################################


import time  
import analogio                        # Imports time functions for delays and timing
import pulseio                     # Imports analog input functions
import board                         # Imports the board's pins
from adafruit_circuitplayground import cp  # Imports Circuit Playground controls


ir_sensor = pulseio.PulseIn(board.IR_RX, maxlen=200, idle_state=True) 
ir_sensor.pause()

SWITCH_ON = True                     # Sets the switch position that turns the system on


DETECT_DELTA = 4                 # Minimum increase in IR light needed to detect a signal
CLEAR_DELTA = 2                  # IR level that must be reached to stop detecting a signal
BASELINE_ADAPTATION = 0.001          # Controls how quickly the background IR reading changes
TONE_FREQUENCY = 440                 # Sets the frequency of the sound in Hertz
LED_COLOR = (0, 0, 127)              # Sets the LED color to blue


SLOW_PULSE_PERIOD = 0.60             # Sets the slowest flashing speed in seconds
FAST_PULSE_PERIOD = 0.15             # Sets the fastest flashing speed in seconds
MAX_SIGNAL_DELTA = 40           # Sets the IR signal strength used for the fastest flashing
STRENGTH_SAMPLES = 5 
SAMPLE_WINDOW = 0.06                # Number of IR readings used to calculate an average


def read_ir_strength():
    """
    Measure the IR pulse strength by counting valid pulses during the sample window.

    Returns:
        int: Number of captured IR pulses whose durations are between 200 and
        3000 microseconds.
    """

    ir_sensor.clear()                 # Removes any previously captured IR pulses
    ir_sensor.resume()                # Starts capturing new IR pulses
    time.sleep(SAMPLE_WINDOW)         # Waits for the configured sample window
    ir_sensor.pause()                 # Stops capturing IR pulses after the window

    valid_pulses = 0                  # Starts the count of valid IR pulses
    for i in range(len(ir_sensor)):   # Checks each captured IR pulse
        if 200 <= ir_sensor[i] <= 3000:  # Accepts pulses within the valid duration range
            valid_pulses += 1         # Increases the count for a valid IR pulse

    return valid_pulses               # Returns the total number of valid IR pulses



def pulse_period(signal_delta):      # Calculates the pulse speed based on IR signal strength
    """
    Calculate the pulse period for the detected IR signal strength.

    Args:
        signal_delta (int or float): The reading above the adapted ambient
            IR level.

    Returns:
        float: Seconds between ON or OFF pulse changes. Stronger signals
        produce shorter periods within the configured minimum and maximum.
    """

    strength = (signal_delta - DETECT_DELTA) / (  # Calculates how strong the detected IR signal is
        MAX_SIGNAL_DELTA - DETECT_DELTA          # Compared to the minimum and maximum values
    )

    strength = max(0, min(strength, 1))  # Keeps the strength value between 0 and 1

    return SLOW_PULSE_PERIOD - strength * (  # Calculates the pulse speed based on signal strength
        SLOW_PULSE_PERIOD - FAST_PULSE_PERIOD  # Stronger signals create shorter pulse periods
    )


def turn_system_off():               # Turns off the sound and NeoPixel LEDs
    """Turn off the speaker tone and all NeoPixel LEDs."""

    cp.stop_tone()                   # Stops the sound coming from the speaker
    cp.pixels.fill((0, 0, 0))        # Turns off all NeoPixel LEDs by setting their color to black


def main():                          # Runs the main program
    """
    Run the IR receiver loop and control the board outputs.

    The function adapts to ambient IR light, reads switch and sensor state,
    and pulses the blue NeoPixels and 440 Hz tone when a signal is detected.
    It always turns off the tone and LEDs when execution leaves the loop.
    """

    signal_detected = False          # Tracks whether an IR signal is currently detected
    light_on = False                 # Tracks whether the LEDs and sound are currently on
    next_toggle = 0                  # Stores the time when the LEDs and sound should switch
    system_was_on = False            # Tracks whether the system was previously turned on
    ambient_level = read_ir_strength()  # Reads the starting IR level to establish the background

    turn_system_off()                # Makes sure the LEDs and sound are off at the start

    try:                             # Starts a try block so the system can shut down safely

        while True:                  # Continuously repeats the program

            if cp.switch != SWITCH_ON:  # Checks if the switch is in the OFF position

                if system_was_on:    # Checks if the system was previously on

                    cp.red_led = False  # Turns off the small red LED
                    turn_system_off()   # Turns off the NeoPixel LEDs and sound
                    system_was_on = False  # Records that the system is now off

                reading = read_ir_strength()  # Reads the current IR sensor value
                ambient_level += (reading - ambient_level) * BASELINE_ADAPTATION  # Slowly updates the background IR level
                signal_detected = False  # Resets the IR detection status
                light_on = False     # Resets the LED and sound status
                next_toggle = 0      # Resets the next pulse time
                time.sleep(0.05)     # Waits briefly before checking the switch again
                continue             # Skips the rest of the loop while the system is off

            if not system_was_on:    # Checks if the system was just turned on

                cp.red_led = True    # Turns on the small red LED to show the system is active
                signal_detected = False  # Resets the IR detection status
                light_on = False     # Makes sure the LEDs and sound start off
                next_toggle = 0      # Resets the next pulse time
                system_was_on = True  # Records that the system is now on

            reading = read_ir_strength()  # Reads the current IR sensor strength
            signal_delta = max(0, reading - ambient_level)  # Calculates how much stronger the IR reading is compared to the normal background level

            if signal_delta > DETECT_DELTA:  # Checks if the IR signal is strong enough to detect

                signal_detected = True  # Records that an IR signal has been detected

            elif signal_delta < CLEAR_DELTA:  # Checks if the IR signal has become too weak

                signal_detected = False  # Records that the IR signal is no longer detected

            if not signal_detected:  # Checks if there is currently no detected IR signal

                ambient_level += (  # Slowly adjusts the background IR level
                    reading - ambient_level  # Accounts for changes in surrounding light
                ) * BASELINE_ADAPTATION

            now = time.monotonic()   # Gets the current running time of the program

            if signal_detected:      # Checks if an IR signal is currently detected

                if now >= next_toggle:  # Checks if it is time to switch the LEDs and sound

                    light_on = not light_on  # Changes the LEDs and sound between ON and OFF

                    if light_on:     # Checks if the LEDs and sound should be on

                        cp.pixels.fill(LED_COLOR)  # Turns on all NeoPixel LEDs with the selected color
                        cp.start_tone(TONE_FREQUENCY)  # Starts playing the selected sound frequency

                    else:           # Runs when the LEDs and sound should be off

                        turn_system_off()  # Turns off the LEDs and sound

                    next_toggle = now + pulse_period(signal_delta) / 2  # Calculates when the next ON/OFF change should happen, Stronger IR signals cause faster flashing and beeping

            else:                   # Runs when no IR signal is detected

                light_on = False    # Records that the LEDs and sound are off
                turn_system_off()   # Turns off the LEDs and sound
                next_toggle = now   # Resets the pulse timer to the current time

            time.sleep(0.005)       # Waits briefly before repeating the loop

    finally:                        # Runs when the program exits the try block

        turn_system_off()           # Makes sure the LEDs and sound are turned off


main()                              # Calls the main function to start the program
