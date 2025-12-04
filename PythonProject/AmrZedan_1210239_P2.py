import shutil
import os
import difflib
import subprocess as sp
from xml.dom import minidom
from  xml.etree import ElementTree as ET

def main():
    while True:
        file_name = input("\nEnter the file name that contains the commands (.txt file ONLY): ")
        generator = None

        # Check if the file exists
        if os.path.exists(file_name):
            while True:
                print("\n=====================")
                print("Shell Commands Manual")
                print("=====================")
                print("Menu:")
                print("(1) Generate Manuals")
                print("(2) Verification")
                print("(3) Search")
                print("(4) Recommendation")
                print("(5) Choose another command input file")
                print("(6) Exit")

                choice = input("Enter your choice: ")

                manual_directory = "manual"
                new_manual_directory = "new_manual"

                if choice == "1":
                    generator = CommandManualGenerator(file_name)
                    generator.generate_manuals(manual_directory, new_manual_directory)
                    print("All manual files were created successfully!")
                elif choice == "2":
                    if(generator != None):
                        print_cmds(generator)
                        verification(manual_directory, new_manual_directory)
                    else:
                        print("You must generate manuals at first")
                elif choice == "3":
                    if(generator != None):
                        print_cmds(generator)
                        search(manual_directory)
                    else:
                        print("You must generate manuals at first")
                elif choice == "4":
                    if(generator != None):
                        print_cmds(generator)
                        recommendation(generator, manual_directory)
                    else:
                        print("You must generate manuals at first")
                elif choice == "5":
                    break
                elif choice == "6":
                    print("Exit ...")
                    shutil.rmtree(new_manual_directory)
                    exit(0)
                else:
                    print("Invalid choice. Try Again!\n")
        else:
            print(f"The file '{file_name}' does not exist!\n")

class CommandManual:
    def __init__(self, command_name):
        self.command_name = command_name
        self.command_description = ""
        self.version_history = ""
        self.example = ""
        self.related_commands = ""

class XmlSerializer:
    def serialize(command_manual):
        manuals_element = ET.Element("Manuals")
        manual_element = ET.SubElement(manuals_element, "CommandManual")
        ET.SubElement(manual_element, "CommandName").text = command_manual.command_name
        ET.SubElement(manual_element, "CommandDescription").text = command_manual.command_description
        ET.SubElement(manual_element, "VersionHistory").text = command_manual.version_history
        ET.SubElement(manual_element, "Example").text = command_manual.example
        ET.SubElement(manual_element, "RelatedCommands").text = command_manual.related_commands
        
        return ET.tostring(manuals_element)

class CommandManualGenerator:
    def __init__(self, input_file):
        self.input_file = input_file
        self.manuals = []

    def generate_manuals(self, manual_directory, new_manual_directory):
        with open(self.input_file, 'r') as file:
            all_commands = []
            for line in file:
                all_commands.append(line.strip())

        print("\nAvailable Commands:")
        for i in range(len(all_commands)):
            command = all_commands[i]
            print(f"({i+1}) {command}")

        print("\nChoose number of commands separated by (space) OR (*) for all:")
        choose = input("Enter your choice: ").strip()

        if choose == '*':
            selected_commands = all_commands
        else:
            selected = []
            for index in choose.split(' '):
                index = index.strip()
                if index.isdigit():
                    selected.append(int(index))

            selected_commands = []
            for index in selected:
                selected_commands.append(all_commands[index - 1])

        for command in selected_commands:
            manual = self._create_manual(command)
            self.manuals.append(manual)
        
        self.create_xml(manual_directory)
        self.create_xml(new_manual_directory)

    def get_available_commands(self):
        available_commands = []
        for manual in self.manuals:
            available_commands.append(manual.command_name)
        return available_commands

    def _create_manual(self, command):
        manual = CommandManual(command)
        try:
            # Description
            description = sp.run(f"man {command} | awk '/^DESCRIPTION/,/^$/' | sed '/^DESCRIPTION/d' | tr -s '\\n' ' '", shell=True, capture_output=True, text=True)
            manual.command_description = ' '.join(description.stdout.splitlines())

            # Example
            example = sp.run(f"sed -n '/^{command} /p' examples.txt | tr '\\n' ' '", shell=True, capture_output=True, text=True)
            manual.example = ' '.join(example.stdout.splitlines())

            # Related Commands
            related_commands = sp.run(f"bash -c 'compgen -c | grep \"{command}\"' | tr '\\n' ' '", shell=True, capture_output=True, text=True)
            manual.related_commands = ' '.join(related_commands.stdout.splitlines())

            # Version
            version = sp.run(f"{command} --version | head -n 1", shell=True, capture_output=True, text=True)
            if version.returncode == 0:
                manual.version_history = ' '.join(version.stdout.splitlines())
            else:
                manual.version_history = "Version not available!"
                
        except sp.CalledProcessError as e:
            print(f"Error: {command}: {e}")
        return manual

    def create_xml(self, output_folder):
        os.makedirs(output_folder, exist_ok=True)

        for manual in self.manuals:
            # Create a separate XML file for each command
            output_file = os.path.join(output_folder, f"{manual.command_name}.xml")

            if (output_folder == "manual" and not os.path.exists(output_file)) or (output_folder == "new_manual"):
                # Prettify the XML data
                xml_str = minidom.parseString(XmlSerializer.serialize(manual)).toprettyxml(indent="  ")

                with open(output_file, 'wb') as xml_file:
                    xml_file.write(xml_str.encode('utf-8').replace(b'<?xml version="1.0" ?>\n', b''))

def print_cmds(generator):
    print("\nAvailable Commands:")
    available_commands = generator.get_available_commands()
    for i in range(0, len(available_commands), 7):
        print("\t".join(available_commands[i:i+7]))

def verification(manual_directory, new_manual_directory):
    cmd = input("\nEnter the command you need to verify: ")

    manual_file = os.path.join(manual_directory, f"{cmd}.xml")
    new_manual_file = os.path.join(new_manual_directory, f"{cmd}.xml")

    if os.path.exists(manual_file):
        if os.path.exists(new_manual_file):
            with open(manual_file, 'r') as old_file, open(new_manual_file, 'r') as new_file:
                old_manual_xml = minidom.parseString(old_file.read())
                new_manual_xml = minidom.parseString(new_file.read())

            old_manual_elements = old_manual_xml.getElementsByTagName("CommandManual")[0]
            new_manual_elements = new_manual_xml.getElementsByTagName("CommandManual")[0]

            all_tags = ["CommandName", "CommandDescription", "VersionHistory", "Example", "RelatedCommands"]

            change_detected = False
            for tag_name in all_tags:
                old_version = old_manual_elements.getElementsByTagName(tag_name)[0].firstChild.data
                new_version = new_manual_elements.getElementsByTagName(tag_name)[0].firstChild.data

                if old_version != new_version:
                    change_detected = True
                    print("\n" + tag_name)
                    print("Old Version: " + old_version)
                    print("New Version: " + new_version)

            if not change_detected:
                print("There are no updates on the manual of " + cmd + " command")

        else:
            print("Manual file not found for the command " + cmd + " in the new manual")
    else:
        print("Manual file not found for the command " + cmd + " in the old manual")


def search(manual_directory):
    cmd = input("\nEnter the command you need to search: ")

    manual_file = os.path.join(manual_directory, f"{cmd}.xml")

    if os.path.exists(manual_file):
        option = input("Options Available: (* => All, v => Version, d => Description, r => Related Commands, e => Example)\nEnter the option you need to view: ")

        root = ET.parse(manual_file).getroot()
        if option == "*":
            print_file_content(manual_file)
        elif option == "v":
            print_element_text(root, "VersionHistory")
        elif option == "d":
            print_element_text(root, "CommandDescription")
        elif option == "r":
            print_element_text(root, "RelatedCommands")
        elif option == "e":
            print_element_text(root, "Example")
        else:
            print("Invalid option!")
    else:
        print("Manual file not found for the command " + cmd)

def print_file_content(manual_file):
    root = ET.parse(manual_file).getroot()
    for child in root:
        for sub_element in child:
            print(sub_element.tag + ": " + sub_element.text + "\n")

def print_element_text(root, element_name):
    elements = root.findall(".//" + element_name)
    for element in elements:
        print(element_name + ": " +  element.text)

def recommendation(generator, manual_directory):
    cmd = input("\nEnter the command you need to search: ")
    
    all_commands = generator.get_available_commands()
    similarity_scores = []
    # Create a list of (command, similarity) pairs
    for command in all_commands:
        description = get_command_description(manual_directory, command)
        compare_text = f"{command} {description}"
        similarity_scores.append((command, difflib.SequenceMatcher(None, cmd, compare_text).ratio()))

    # Sort the list by similarity
    similarity_scores.sort(key=lambda x: x[1], reverse=True)

    # Top 3 similar commands
    print("\nCommand Recommendations:")
    i = 1
    for recommendation, similarity in similarity_scores[:3]:
        print(f"{i}. {recommendation}")
        i += 1

def get_command_description(manual_directory, command):
    manual_file = os.path.join(manual_directory, f"{command}.xml")
    if os.path.exists(manual_file):
        root = ET.parse(manual_file).getroot()
        description_elements = root.findall(".//CommandDescription")
        if description_elements:
            return description_elements[0].text

if __name__ == "__main__":
    main()