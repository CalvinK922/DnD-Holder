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
    for idx, name in enumerate(name, 1):
        c = holder.characters[name]
        print(f"idx. {name} (Lvl {c['level']} {c['race']} {c['class']}) - HP: {c['current_hp']}/{c['max_hp']}")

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

            elif
