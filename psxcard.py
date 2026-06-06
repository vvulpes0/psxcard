import sjis

blocksize=0x2000
framesize=0x80

def getframe(data,block,frame):
    return data[ block*blocksize + frame*framesize
               : block*blocksize + (frame+1)*framesize
               ]
def gettitle(data,block):
    return sjis.decode(getframe(data,block,0)[0x4:0x44]).strip(' \x00')

def geticonframe(data,block,n):
    icon = getframe(data,block,n+1)
    icondata = []
    for colpair in icon:
        left = colpair%16
        right = colpair//16
        icondata.extend([left,right])
    return icondata

def geticonframes(data,block):
    display = int(getframe(data,block,0)[2])
    frames = [];
    if display in [0x11, 0x12, 0x13, 0x16, 0x17, 0x18]:
        frames.append(geticonframe(data,block,0))
    if display in [0x12, 0x13, 0x17, 0x18]:
        frames.append(geticonframe(data,block,1))
    if display in [0x13, 0x18]:
        frames.append(geticonframe(data,block,2))
    return frames

def getclut(data,block):
    cdata = getframe(data,block,0)
    offset = 0x60
    count = 16
    out = []
    tindex = None
    for i in range(count):
        color  = int(cdata[offset + 2*i + 1]) * 256
        color += int(cdata[offset + 2*i])
        blue  = color//32//32%32
        green = color//32    % 32
        red   = color        % 32
        alpha = 0 if color == 0 else 1
        if tindex is None and color == 0:
            tindex = i
        out.append((red, green, blue, alpha))
    return out, tindex

def getfiles(data):
    entries = []
    for i in range(1,16):
        frame = getframe(data,0,i)
        if frame[0] == 0x51:
            entries.append(getdirent(data, i))
    return entries

def getdirent(data, i):
    frame = getframe(data,0,i)
    name = sjis.decode(frame[0x0a:0x20]).strip(' \x00')
    size = (frame[4]+frame[5]*256+frame[6]*256**2+frame[7]*256**3)//0x2000
    blocks = []
    current = frame
    j = i
    while current[8] != 0xff:
        if j in blocks:
            break # cycle
        blocks.append(j)
        j = current[8] + 1
        current = getframe(data,0,j)
    blocks.append(j)
    return {
        'availablity': frame[0],
        'name': name,
        'size': size,
        'blocks': blocks,
    }
