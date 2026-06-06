import sys
import psxcard

def compresslzw(data,nroots):
    codestream = []
    basetable = dict()
    stringtable = dict()
    nbits = 0
    for i in range(nroots):
        basetable[bytes([i])] = len(basetable)
        if i == 2**nbits:
            nbits += 1
    ognbits = nbits
    stringtable = dict(basetable)
    current = b''
    for byte in data:
        byte = bytes([byte])
        if current + byte in stringtable:
            current += byte
        else:
            stringtable[current + byte] = len(stringtable)
            codestream.append((stringtable[current], nbits))
            if len(stringtable) == 2**nbits + 1:
                nbits += 1
                if nbits == 13:
                    codestream.append((stringtable[nroots - 2]), nbits)
                    nbits = ognbits
                    stringtable = dict(basetable)
            current = byte
    codestream.append((stringtable[current], nbits))
    return codestream

def packbits(lzw):
    outdata = b''
    block = []
    value = 0
    packed = 0
    for (x,n) in lzw:
        remaining = x
        nbits = n
        for i in range(nbits):
            value |= (remaining%2)<<packed
            remaining //= 2
            packed += 1
            if packed == 8:
                block.append(value)
                value = 0
                packed = 0
                if len(block) == 255:
                    block.insert(0, len(block))
                    outdata += bytes(block)
                    block = []
        if x == 2**nbits - 1:
            nbits += 1
    if packed != 0:
        block.append(value)
    if len(block) != 0:
        block.insert(0, len(block))
        outdata += bytes(block)
    return outdata

def emitgif(clut,frames):
    palette, tindex = clut
    palbits = 5
    pixelbits = 4
    widthle = bytes([16,0]) # width, little-endian
    heightle = bytes([16,0]) # width, little-endian
    code_clear = 2**pixelbits
    code_end = code_clear + 1
    # header
    gif  = b'GIF89a' + widthle + heightle
    gif += bytes([0x80 | ((palbits - 1)<<4) | (pixelbits - 1)])
    gif += bytes([0x80,0])
    # Global Color Map
    for rgba in palette:
        gif += bytes([x*255//31 for x in rgba[:3]])
    # frames.append(frames[-1]) # fix ffmpeg for testing lol
    # Application Extension Block (Netscape)
    gif += b'!'
    gif += bytes([0xff, 11])
    gif += b'NETSCAPE2.0'
    gif += bytes([3, 1, 255, 255, 0])
    # Emit Frames
    for frame in frames:
        for i,p in enumerate(frame):
            if palette[p][-1] == 0:
                frame[i] = tindex
        # Graphic Control Extension from GIF89a
        gif += b'!' # extension block introducer
        gif += bytes([0xf9, 4]) # graphic control extension
        flags = 0x80 | (0 if tindex is None else 1) # disposal 2, maybe trans
        gif += bytes([flags])
        gif += bytes([20, 0]) # centiseconds, little-endian
        gif += bytes([0 if tindex is None else tindex]) # transparency index
        gif += bytes([0]) # end of graphic control extension block
        # descriptor
        gif += b',' # image introducer
        gif += bytes([0,0,0,0]) # start at origin
        gif += widthle + heightle
        gif += bytes([0])
        # data
        gif += bytes([pixelbits])
        comp = compresslzw(frame + [code_end], 2**pixelbits + 2)
        comp = [(code_clear, pixelbits + 1)] + comp
        gif += packbits(comp)#, pixelbits + 1)
        gif += bytes([0]) # terminate stream
    gif += b';'
    return gif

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
    block = files[0]['blocks'][0]
    if len(files) > 1:
        choice = 0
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
        block = files[choice - 1]['blocks'][0]
    sys.stdout.buffer.write(
        emitgif(psxcard.getclut(data,block),
                psxcard.geticonframes(data, block)))

if __name__ == '__main__':
    main()
