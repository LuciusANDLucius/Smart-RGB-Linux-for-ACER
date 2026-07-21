import os
from time import sleep as sleep

(
    mode_choice,
    zone_list,
    speed_choice,
    bright_choice,
    direction_choice,
    color_choice,
    final_command,
) = ([], [], [], [], [], [], [])
choice = 0


def setup():
    if not (".keyboard_cache" in [f for f in os.listdir(".") if f.startswith(".")]):
        os.system("touch .keyboard_cache")


def prep():
    global mode_choice, speed_choice, bright_choice, direction_choice, color_choice, final_command, zone_list
    
    # Nếu là chế độ Static và có thiết lập màu riêng cho từng vùng
    if mode_choice and mode_choice[0] == 0 and isinstance(color_choice, dict):
        for zone_id, rgb in color_choice.items():
            cmd = f"./facer_rgb.py -m 0 -z {zone_id} -cR {rgb[0]} -cG {rgb[1]} -cB {rgb[2]} "
            final_command.append(cmd)
    else:
        # Giữ nguyên logic gốc cho các hiệu ứng động toàn bàn phím
        command = "./facer_rgb.py "
        if mode_choice:
            command += f"-m {mode_choice[0]} "
        if speed_choice:
            command += f"-s {speed_choice[0]} "
        if bright_choice:
            command += f"-b {bright_choice[0]} "
        if direction_choice:
            command += f"-d {direction_choice[0]} "
        if color_choice and isinstance(color_choice, list):
            command += f"-cR {color_choice[0]} -cG {color_choice[1]} -cB {color_choice[2]} "
        
        if zone_list:
            for z in zone_list:
                final_command.append(command + f"-z {z} ")
        else:
            final_command.append(command)


def speed():
    global speed_choice, choice
    try:
        choice = int(input("Enter the Value of Speed [0-9] \n0 -> Static\n1 -> Slowest\n9 -> Fastest\nJust Press Enter to use the Default Value: "))
    except ValueError:
        os.system("clear")
        return None
    if choice < 0 or choice > 9:
        print("Invalid Choice. Try again")
        sleep(1.5)
        os.system("clear")
        speed()
    else:
        speed_choice.append(choice)
        os.system("clear")


def bright():
    global choice, bright_choice
    try:
        choice = int(input("Enter the Value of Brightness [0-100]\n0 -> Switched Off\n100 -> Brightest\nJust Press Enter to use the Default Value: "))
    except ValueError:
        os.system("clear")
        return None
    if choice < 0 or choice > 100:
        print("Invalid Choice. Try again")
        sleep(1.5)
        os.system("clear")
        bright()
    else:
        bright_choice.append(choice)
        os.system("clear")


def direction():
    global direction_choice, choice
    try:
        choice = int(input("Enter the Direction of Animation [1/2]\n1 -> Right to Left\n2 -> Left to Right\nJust Press Enter to use the Default Value: "))
    except ValueError:
        os.system("clear")
        return None
    if choice not in [1, 2]:
        print("Invalid Choice. Try again")
        sleep(1.5)
        os.system("clear")
        direction()
    else:
        direction_choice.append(choice)
        os.system("clear")


def get_rgb_input(prompt_msg):
    raw = input(prompt_msg)
    if len(raw) == 0:
        return [255, 255, 255]
    try:
        parts = [int(i) for i in raw.split() if i != ""]
        if len(parts) != 3 or any(p < 0 or p > 255 for p in parts):
            print("RGB values must be 3 numbers between 0 - 255! Try again.")
            sleep(1.5)
            return get_rgb_input(prompt_msg)
        return parts
    except ValueError:
        print("Invalid Values. Try Again!")
        sleep(1.5)
        return get_rgb_input(prompt_msg)


def custom_static_setup():
    global color_choice
    color_choice = {}
    print("--- CUSTOM COLOR PER ZONE ---")
    print("Keyboard has 4 zones from Left (1) to Right (4).")
    
    for z in range(1, 5):
        print(f"\n>>> Configuring ZONE {z}:")
        rgb = get_rgb_input(f"Enter RGB code for Zone {z} (e.g., 255 0 255 for Pink) or Enter for White: ")
        color_choice[z] = rgb
    os.system("clear")


def rerun():
    global final_command
    with open(".keyboard_cache", "r") as file:
        data = file.read()
    if data:
        for cmd in data.split(","):
            if cmd.strip():
                os.system(cmd)
    exit()


def run():
    global final_command
    for i in final_command:
        os.system(i)
    with open(".keyboard_cache", "w") as file:
        file.write(",".join(final_command))


def mode():
    global mode_choice, choice, color_choice
    print("Choose the RGB Mode")
    print("1. Static (Custom Per Zone!)")
    print("2. Breathing")
    print("3. Neon")
    print("4. Wave")
    print("5. Shifting")
    print("6. Zoom")
    print("7. Re-Run the Last Command")
    print("0. Exit")
    try:
        choice = int(input("Enter your choice: "))
        os.system("clear")
        if choice == 1:
            mode_choice.append(0)
            custom_static_setup()
        elif choice == 2:
            mode_choice.append(1)
            speed()
            bright()
            color_choice = get_rgb_input("Enter RGB code (e.g., 255 255 255) or Enter for White: ")
            os.system("clear")
        elif choice == 3:
            mode_choice.append(2)
            speed()
            bright()
        elif choice == 4:
            mode_choice.append(3)
            speed()
            bright()
            direction()
        elif choice == 5:
            mode_choice.append(4)
            speed()
            bright()
            color_choice = get_rgb_input("Enter RGB code (e.g., 255 255 255) or Enter for White: ")
            os.system("clear")
            direction()
        elif choice == 6:
            mode_choice.append(5)
            speed()
            bright()
            color_choice = get_rgb_input("Enter RGB code (e.g., 255 255 255) or Enter for White: ")
            os.system("clear")
        elif choice == 7:
            rerun()
        elif choice == 0:
            exit()
        else:
            print("Invalid Choice")
            sleep(2)
            os.system("clear")
            mode()
    except ValueError:
        print("Invalid Values. Try Again")
        sleep(1.5)
        os.system("clear")
        mode()


def start():
    try:
        os.system("clear")
        setup()
        mode()
        prep()
        run()
    except KeyboardInterrupt:
        print("\nExiting the Program")
        exit()


if __name__ == "__main__":
    start()