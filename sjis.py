_kata  = ' ｡｢｣､･ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝﾞﾟ'
_rows = dict()
_rows[1] = dict([(x + 0x21, c)
    for x,c in enumerate(
        ' 、。,.・:;?!゛゜´`¨^‾_ヽヾゝゞ〃仝々〆〇ー—‐/\\〜‖|…‥‘’“”()〔〕[]'
        '{}〈〉《》「」『』【】+−±×÷=≠<>≦≧∞∴♂♀°′″℃¥$¢£%#&*@§☆★○●◎◇'
    )
])
_rows[3] = dict([(ord(c), c)
    for c in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
])
def decode(data):
    out = []
    i = 0
    while i < len(data):
        c = data[i]
        if 0x80 == c or 0xa0 == c or 0xf0 <= c:
            raise ValueError('invalid leading byte ' + hex(c) +
                             ' at offset ' + str(i))
        elif c == 0x5C:
            out.append('¥')
        elif c == 0x7E:
            out.append('‾')
        elif c < 0x80:
            out.append(chr(c))
        elif 0xa0 < c < 0xe0:
            out.append(_kata[c - 0xa0])
        else:
            if i + 1 >= len(data):
                raise ValueError('end of buffer looking for trailing byte')
            i += 1
            c2 = data[i]
            row = 2*((c - (0 if c < 0xe0 else 0x40)) - 0x81) + 1
            row += 0 if c2 < 0x9f else 1
            if c2 < 0x40:
                raise ValueError('invalid trailing byte ' + hex(c) +
                                 ' at offset ' + str(i))
            elif c2 < 0x7f:
                j = c2 - 0x3f
            elif c2 < 0x9f:
                j = c2 - 0x40
            else:
                j = c2 - 0x9e
            j += 0x20
            if row not in _rows:
                raise ValueError('bad row number: ' + str(row))
            rowdict = _rows[row]
            if j not in rowdict:
                raise ValueError(' '.join(['bad sequence:',hex(c),hex(c2),
                                           ''.join(['(', str(row),
                                                    ', ',hex(j)[2:],')'
                                                   ])
                                          ]))
            out.append(rowdict[j])
        i += 1
    return ''.join(out)
