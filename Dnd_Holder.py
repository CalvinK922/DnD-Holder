import json
import os
import random
import sys
import textwrap 







class CharacterHolder:

    def __init__(self, filename="dnd_characters.json"):
        self.filename = filename
        self.characters = self.load_characters()

    def load_characters(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as file:
                return json.load(file)
        return {}

    def save_characters(self):
        with open(self.filename, "w", encoding="utf-8") as file:
            json.dump(self.characters, file, indent=4)

    @staticmethod
    def roll_dice(sides=20, count=1, modifier=0):
        rolls = [random.randint(1, sides) for _ in range(count)]
        total = sum(rolls) + modifier
        return {"rolls": rolls, "modifier": modifier, "total": total}

    @staticmethod
    def generate_random_stats():
        stat_names = ["STR", "DEX", "CON", "INT", "WIS", "CHA"]
        stats = {}
        for stat in stat_names:
            rolls = [random.randint(1, 6) for _ in range(4)]
            rolls.remove(min(rolls))
            stats[stat] = sum(rolls)
        return stats

    def create_character(self, name, race, char_class, level, max_hp, stats, backstory="", image_path=""):
        self.characters[name] = {
            "race": race,
            "class": char_class,
            "level": level,
            "max_hp": max_hp,
            "current_hp": max_hp,
            "stats": stats,
            "inventory": [],
            "backstory": backstory,
            "image_path": image_path

        }
        self.save_characters()


    def update_backstory(self, name, backstory):
        self.characters[name]["backstory"] = backstory
        self.save_characters()

    def update_image(self, name, image_path):
        self.characters[name]["image_path"] = image_path
        self.save_characters()

    def get_modifier(self, name, stat):
        score = self.characters[name]["stats"].get(stat.upper(), 10)
        return (score - 10) // 2 

    def ability_check(self, name, stat):
        mod = self.get_modifier(name, stat)
        return self.roll_dice(sides=20, count=1, modifier=mod)

    def update_hp(self, name, amount): 
        char = self.characters[name]
        char["current_hp"] = max(0, min(char["max_hp"], char["current_hp"] + amount))
        self.save_characters()
        return char["current_hp"]

    def add_item(self, name, item):
        self.characters[name]["inventory"].append(item)
        self.save_characters()

    def remove_item(self, name, item):
        if item in self.characters[name]["inventory"]:
            self.characters[name]["inventory"].remove(item)
            self.save_characters()
            return True
        return False


def format_wrapped_text(text, width=65):
    if not text:
        return "No backstory added yet."
    paragraphs = text.split("\n")
    wrapped_paragraphs = [
        textwrap.fill(p, width=width) if p.strip() else ""
        for p in paragraphs
    ]
    return "\n".join(wrapped_paragraphs)

def open_image_file(image_path):
    if not image_path:
        print("No portrait linked to this character.")
        return

    if not os.path.exists(image_path):
        print(f"Image file not found at: {image_path}")
        return

    try:
        if sys.platform == "win32":
            os.startfile(image_path)
        elif sys.platform == "darwin":
            subprocess.run(["open", image_path], check=True)
        else:
            subprocess.run(["xdg-open", image_path], check=True)
        print(f"Opened portrait: {image_path}")
    except Exception as e:
        print(f"Could not open image: {e}")

def get_multiline_input(prompt):
    print(prompt)
    print("(Press Enter twice on an empty line when finished):")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    return "\n".join(lines)

def clean_path_input(raw_path):
    return raw_path.strip('"').strip("'")

def select_character(holder):
    if not holder.characters:
        print("\nNo characters found. Create one first!")
        return None

    names = list(holder.characters.keys())
    print("\n--- Saved Characters---")
    for idx, name in enumerate(names, 1):
        c = holder.characters[name]
        print(f"{idx}. {name} (Lvl {c['level']} {c['race']} {c['class']}) - HP: {c['current_hp']}/{c['max_hp']}")

    choice = input("Enter character name or number: ").strip()
    if choice.isdigit() and 1 <= int (choice) <= len(names):
        return names[int(choice) - 1]
    for name in names:
        if name.lower() == choice.lower():
            return name

    print("Character not found.")
    return None

def main():
    holder = CharacterHolder()

    while True:
        print("\n===========================")
        print(" D&D 5e Character Holder")
        print("===========================")
        print("1. Create New Character")
        print("2. View Character Sheet")
        print("3. View Character Portrait (Image)")
        print("4. Roll Ability Check")
        print("5. Update HP (Damage / Heal)")
        print("6. Manage Inventory")
        print("7. Edit Backstory / Flavor Text")
        print("8. Set / Update Character Portrait")
        print("9. Free Dice Roller (e.g. 2d6+3)")
        print("10. Delete Character")
        print("11. Exit")

        choice = input("\nSelect an option (1-11): ").strip()

        if choice == "1":
            name = input("Character Name: ").strip()
            if not name:
                print("Name cannot be empty.")
                continue
            race = input("Race: ").strip()
            char_class = input("Class: ").strip()
            try:
                level = int(input("Level (default 1): ").strip() or 1)
                max_hp = int(input("Max HP (default 10): ").strip() or 10)
            except ValueError:
                print("Invalid number entered. Using defaults (Level 1, HP 10).")
                level, max_hp = 1, 10

            stat_choice = input("Roll random stats (4d6 drop lowest)? (y/n): ").strip().lower()
            if stat_choice == "y":
                stats = holder.generate_random_stats()
                print(f"Rolled Stats: {stats}")
            else:
                stats = {}
                for stat in ["STR", "DEX", "CON", "INT", "WIS", "CHA"]:
                    val = input(f"Enter {stat} (default 10): ").strip()
                    stats[stat] = int(val) if val.isdigit() else 10

            raw_img = input("Portrait image path (drag & drop file, or press Enter to skip): ")
            image_path = clean_path_input(raw_img)

            backstory = get_multiline_input("\nEnter Backstory / Flavor Text (or press Enter to skip):")

            holder.create_character(name, race, char_class, level, max_hp, stats, backstory, image_path)
            print(f"\nSaved {name} to {holder.filename}!")

        elif choice == "2":
            name = select_character(holder)
            if name:
                c = holder.characters[name]
                print(f"\n=== {name} ===")
                print(f"Lvl {c['level']} {c['race']} {c['class']}")
                print(f"HP: {c['current_hp']} / {c['max_hp']}")

                img = c.get("image_path")
                print(f"Portrait: {os.path.basename(img) if img else 'None'}")

                print("Stats:")
                for stat, score in c["stats"].items():
                    mod = holder.get_modifier(name, stat)
                    sign = "+" if mod >= 0 else ""
                    print(f" {stat}: {score} ({sign}{mod})")

                inv = ", ".join(c["inventory"]) if c["inventory"] else "Empty"
                print(f"Inventory: {inv}")

                wrapped_story = format_wrapped_text(c.get("backstory", ""), width=65)
                print(f"\n--- Backstory / Flavor Text ---\n{wrapped_story}")


        elif choice == "3":
            name = select_character(holder)
            if name:
                img_path = holder.characters[name].get("image_path", "")
                open_image_file(img_path)

        elif choice == "4":
            name = select_character(holder)
            if name:
                stat = input("Which stat? (STR, DEX, CON, INT, WIS, CHA): ").strip().upper()
                if stat in ["STR", "DEX", "CON", "INT", "WIS", "CHA"]:
                    res = holder.ability_check(name, stat)
                    sign = "+" if res["modifier"] >= 0 else ""
                    print(f"\n{name} {stat} Check: Rolled {res['rolls']} ({sign}{res['modifier']}) = {res['total']}")
                else:
                    print("Invalid stat name.")

            elif choice == "5":
                name = select_character(holder)
                if name:
                    try:
                        amount = int(input("Enter HP change(e.g., -5 for damage, 8 for healing): ").strip())
                        new_hp = holder.update_hp(name, amount)
                        max_hp = holder.characters[name]["max_hp"]
                        print(f"{name}'s Hp is now {new_hp}/{max_hp}.")
                    except ValueError:
                        print("Please enter a valid integer.")


            elif choice == "6":
                name = select_character(holder)
                if name:
                    action = input("Type 'add' or 'remove': ").strip().lower()
                    item = input("Item name: ").strip()
                    if action == "add" and item:
                        holder.add_item(name, item)
                        print(f"Added '{item}' to {name}'s inventory.")
                    elif action == "remove" and item:
                        if holder.remove_item(name, item):
                            print(f"Removed '{item}' from {name}'s inventory")
                        else:
                            print(f"'{item}' not found in inventory.")

            elif choice == "7":
                name = select_character(holder)
                if name:
                    current_story = holder.characters[name].get("backstory", "")
                    if current_story:
                        print(f"\nCurrent Backstory:\n{format_wrapped_text(current_story)}\n")

                    mode = input("Type 'replace' to overwrite or 'append' to add new lines: ").strip().lower()
                    new_text = get_multiline_input("Enter text:")

                    if mode == "append" and current_story:
                        updated_story = f"{current_story}\n\n{new_text}"
                    else:
                        updated_story = new_text

                    holder.update_backstory(name, updated_story)
                    print(f"Updated backstory for {name}!")
            
            elif choice == "8":
                name = select_character(holder)
                if name:
                    raw_img = input("Enter new image path (or drag & drop file into terminal): ")
                    image_path = clean_path_input(raw_img)
                    holder.update_image(name, image_path)
                    print(f"Updated portrait path for {name}!")

            elif choice == "9":
                dice_str = input("Enter dice roll (e.g., 1d20, 2d6+3, 1d8-1): ").strip().lower()
                try:
                    mod = 0
                    if "+" in dice_str:
                        dice_part, mod_part = dice_str.split("+")
                        mod = int(mod_part)
                    elif "-" in dice_str:
                        dice_part, mod_part = dice_str.split("-")
                        mod = -int(mod_part)
                    else:
                        dice_part = dice_str

                    count_str, sides_str = dice_str.split("d")
                    count = int(count_str) if count_str else 1
                    sides = int(sides_str)

                    res = holder.roll_dice(sides=sides, count=count, modifier=mod)
                    print(f"Rolls {res['rolls']} | Modifier: {res['modifier']} | Total {res['total']}")
                except Exception:
                    print("Invalid format. Try something like '1d20' or '2d6+3'.")

            elif choice == "10":
                name = select_character(holder)
                if name:
                    confirm = input(f"Are you sure you want to delete {name}? (y/n): ").strip().lower()
                    if confirm == "y":
                        del holder.characters[name]
                        holder.save_characters()
                        print(f"{name} has been deleted.")

            elif choice == "11":
                print("Goodbye, adventurer!")
                break

            else: 
                print("Invalid options. Please choose 1-11.")


if __name__ == "__main__":
    main()
 