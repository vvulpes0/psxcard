import sys
import psxcard

def main():
    if len(sys.argv) != 2:
        sys.stderr.write('usage: python3 icon.py cardfile\n')
        exit(1)
    infile = open(sys.argv[1],'rb')
    data = infile.read()
    infile.close()

    files = psxcard.getfiles(data)
    if len(files) == 0:
        sys.stderr.write('no files on card\n')
        exit(1)
    choice = 0
    if len(files) > 1:
        while not (0 < choice <= len(files)):
            for i,entry in enumerate(files):
                title = psxcard.gettitle(data, entry['blocks'][0])
                sys.stderr.write(''.join([str(i + 1).rjust(2),': ',
                                          entry['name'].ljust(22),
                                          title,
                                          '\n']))
            sys.stderr.write('X to exit\n')
            sys.stderr.write('? ')
            choice = input()
            if choice.isdigit():
                choice = int(choice)
            elif choice == '':
                choice = 0
            elif choice[0].lower() in 'xq':
                exit(1)
            else:
                choice = 0
        choice -= 1

    with open(files[choice]['name'], 'wb') as outfile:
        for block in files[choice]['blocks']:
            for frame in range(64):
                outfile.write(psxcard.getframe(data,block,frame))

if __name__ == '__main__':
    main()
