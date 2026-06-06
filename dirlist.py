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
    for i,entry in enumerate(files):
        title = psxcard.gettitle(data, entry['blocks'][0])
        print(''.join([str(i + 1).rjust(2),': ',
                       entry['name'].ljust(22),
                       title]))

if __name__ == '__main__':
    main()
