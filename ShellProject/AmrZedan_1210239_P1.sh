# Create a directory for the documentation files
manual_directory="manual"
mkdir "$manual_directory"

new_manual_directory="new_manual"
mkdir "$new_manual_directory"

# Array of command names
commands=("lspci" "cat" "date" "ls" "cp" "mv" "rm" "mkdir" "rmdir" "chmod" "chown" "gzip" "find" "who" "nano" "pico" "sort" "free")

generate_doc() {
    directory="$1"

    for cmd in "${commands[@]}"
    do
        # Create the file
        file_name="$directory/$cmd.txt"
        touch "$file_name"

        # Description
        description=$(man "$cmd" | awk '/^DESCRIPTION/,/^$/' | sed '/^DESCRIPTION/d' | tr -s '\n' ' ')

        # Example
        example=$(sed -n "/^$cmd /p" examples.txt | tr '\n' ' ')

        # Related commands
        related_commands=$(compgen -c | grep "$cmd" | tr '\n' ' ')

        # Version
        version=$("$cmd" --version | head -n 1)

        printf "NAME\t$cmd\nDESCRIPTION\t$description\nEXAMPLE\t$example\nRELATED COMMANDS\t$related_commands\nVERSION\t$version\n" | column -W 2 -s $'\t' -t >"$file_name"
    done
}

generate_doc "$manual_directory"

print_cmds() {
    printf "All Available commands:\n"
    count=0
    for cmd in "${commands[@]}"
    do
        printf "$cmd\t"
        count=$((count+1))
        if [ "$count" -eq 5 ]
        then
            count=0
            printf "\n"
        fi
    done
}

verification() {
    generate_doc "$new_manual_directory"
    print_cmds

    printf "\nEnter the command you need to verify: "
    read cmd

    if [ -e "$manual_directory/$cmd.txt" ]
    then
        result=$(diff -s "$manual_directory/$cmd.txt" "$new_manual_directory/$cmd.txt")
        if [ "$result" == "Files $manual_directory/$cmd.txt and $new_manual_directory/$cmd.txt are identical" ]
        then
            printf "There are no updates on the manual of $cmd cmd\n"
        else
            printf "There are some updates on the manual of $cmd cmd:\n"
            echo "$result" | sed '1d' | grep '^[<>]' | sed -e 's/^</Old Version: /' -e 's/^>/New Version: /'
        fi
    else
        echo "Manual file not found for the command $cmd"
    fi
}

search(){
    print_cmds

    printf "\nEnter the command you need to search: "
    read cmd

    printf "\nEnter the option you need to view:\nOption Available: ( * ==> All, v ==> Version, d ==> Description, r ==> Related Commands, e ==> Example )\n"
    read option

    if [ -e "$manual_directory/$cmd.txt" ]
    then
        if [ "$option" == "*" ]
        then
            cat "$manual_directory/$cmd.txt"
        elif [ "$option" == "v" ]
        then
            grep '^VERSION[[:space:]]' "$manual_directory/$cmd.txt"
        elif [ "$option" == "d" ]
        then
            sed -n '/^DESCRIPTION[[:space:]]/,/^EXAMPLE/{/^EXAMPLE/!p}' "$manual_directory/$cmd.txt"
        elif [ "$option" == "r" ]
        then
            sed -n '/^RELATED COMMANDS[[:space:]]/,/^VERSION/{/^VERSION/!p}' "$manual_directory/$cmd.txt"
        elif [ "$option" == "e" ]
        then
            grep '^EXAMPLE[[:space:]]' "$manual_directory/$cmd.txt"
        else
            printf "Invalid option!"
        fi
    else
        printf "Manual file not found for the command $cmd"
    fi
}

recommendation(){
    printf "Recommendation :("
}

while true
do
    # Display the menu
    printf "\n=========================\n"
    printf "Linux/Unix cmd Manual\n"
    printf "=========================\n"
    printf "Menu:\n"
    printf "(1) Verification\n"
    printf "(2) Search\n"
    printf "(3) Recommendation\n"
    printf "(4) Exit\n"

    printf "Enter your choice: "
    read choice

    if [ "$choice" -eq 1 ]
    then
        verification
    elif [ "$choice" -eq 2 ]
    then
        search
    elif [ "$choice" -eq 3 ]
    then
        recommendation
    elif [ "$choice" -eq 4 ]
    then
        printf "Exit ..."
        break
    else
        printf "Invalid choice. Try Again!"
    fi
done