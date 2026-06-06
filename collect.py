import os.path
import sys

blocksize=0x2000
framesize=0x80

def write(buffer, data, offset):
    """
    Overwrite the given region with the given data, truncating at the end.

    Parameters
    ==========
    buffer -- list of int [0-255], representing memory buffer
    data   -- bytes, to overwrite with
    offset -- int, initial location for the write
    """
    for x in data:
        if offset >= len(buffer):
            return
        buffer[offset] = x
        offset += 1

def writebf(buffer, data, block, frame, offset=0):
    write(buffer, data, block*blocksize + frame*framesize + offset)

def cksum(data, block, frame):
    a = 0
    offset = block*blocksize + frame*framesize
    for x in data[offset : offset + framesize - 1]:
        a ^= x
    data[offset + framesize - 1] = a

def include(data, block, filename):
    with open(filename, 'rb') as file:
        fdata = file.read()
        nblocks = (len(fdata) + blocksize - 1)//blocksize
        if block + nblocks > 16:
            raise ValueError('space exhausted')
        writebf(data, fdata, block, 0)
        dirent = [0x51,0,0,0]
        x = nblocks*blocksize
        for _ in range(4):
            dirent.append(x%256)
            x //= 256
        dirent.extend([block,0] if nblocks > 1 else [0xff,0xff])
        dirent.extend(bytes(os.path.basename(filename),'shift-jis')[:20])
        writebf(data, dirent, 0, block)
        cksum(data, 0, block)
        block += 1
        nblocks -= 1
        while nblocks > 0:
            dirent = [0x52 if nblocks > 1 else 0x53, 0, 0, 0]
            dirent.extend([0,0,0,0])
            dirent.extend([block,0] if nblocks > 1 else [0xff,0xff])
            writebf(data, dirent, 0, block)
            cksum(data, 0, block)
            block += 1
            nblocks -= 1
    return block

if __name__ == '__main__':
    memcard = [0 for _ in range(128*1024)]
    write(memcard, b'MC', 0)
    cksum(memcard, 0, 0)
    # directory entries
    for i in range(1,16):
        writebf(memcard, bytes([0xa0]),0,i)
        writebf(memcard, bytes([0xff,0xff]),0,i,8)
        cksum(memcard,0,i)
    # bad sector remapping (none)
    for i in range(16,36):
        writebf(memcard, bytes([0xff,0xff,0xff,0xff]),0,i)
        writebf(memcard, bytes([0xff,0xff]),0,i,8)
        cksum(memcard,0,i)
    # "write test" frame
    writebf(memcard, b'MC', 0, 63)
    cksum(memcard, 0, 63)
    # file content
    block = 1
    for fname in sys.argv[1:]:
        block = include(memcard, block, fname)
    sys.stdout.buffer.write(bytes(memcard))
