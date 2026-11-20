"""Interactive joystick axis and button diagnostic.

Run from controls/joystick:
    python Tools/JoystickmappingTest.py

The reported indexes are the zero-based pygame indexes used in config.yaml.
"""
import time
import pygame


def main() -> None:
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        raise SystemExit("No joystick detected.")

    joystick = pygame.joystick.Joystick(0)
    joystick.init()

    print(f"Joystick: {joystick.get_name()}")
    print(f"Axes: {joystick.get_numaxes()}")
    print(f"Buttons: {joystick.get_numbuttons()}")
    print(f"Hats: {joystick.get_numhats()}")
    print("Move controls or press buttons. Press Ctrl+C to exit.")

    last_axes: dict[int, float] = {}

    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.JOYBUTTONDOWN:
                    print(f"Button {event.button}: PRESSED", flush=True)
                elif event.type == pygame.JOYBUTTONUP:
                    print(f"Button {event.button}: RELEASED", flush=True)
                elif event.type == pygame.JOYAXISMOTION:
                    value = round(event.value, 2)
                    if last_axes.get(event.axis) != value:
                        print(f"Axis {event.axis}: {value:+.2f}", flush=True)
                        last_axes[event.axis] = value
                elif event.type == pygame.JOYHATMOTION:
                    print(f"Hat {event.hat}: {event.value}", flush=True)

            time.sleep(0.02)
    except KeyboardInterrupt:
        print("\nJoystick test stopped.")
    finally:
        joystick.quit()
        pygame.quit()


if __name__ == "__main__":
    main()
