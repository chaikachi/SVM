import argparse

a_const = 13
a_read = 7
a_write = 5
a_sub = 12

def parser():
    parser = argparse.ArgumentParser()
    parser.add_argument('textfile', type = str)
    parser.add_argument('binaryfile', type = str)
    parser.add_argument('--test', action='store_true')
    return parser.parse_args()

def assemble(args):
    commands = []
    with open(args.textfile, "r") as r:
        for line in r:
            c_line = line.strip().replace(" ","")
            if c_line == "":
                continue
            f_line = c_line.split("=")
            left = f_line[0]
            right = f_line[1]
            if "-" in right:
                a = 12
                c_right = right.split("-")
                d = int(left.lstrip("*"))
                c = int(c_right[0].lstrip("*"))
                b = int(c_right[1].lstrip("*"))
                commands.append({'A': a, 'B': b, 'C': c, 'D': d})
            elif "+" in right:
                a = 7
                c_right = right.split("+")
                b = int(left.lstrip("*"))
                c = int(c_right[1].rstrip(")"))
                d = int(c_right[0].lstrip("*("))
                commands.append({'A': a, 'B': b, 'C': c, 'D': d})
            elif "*" in right:
                a = 5
                c = int(left.lstrip("*"))
                b = int(right.lstrip("*"))
                commands.append({'A': a, 'B': b, 'C': c})
            else:
                a = 13
                b = int(left.lstrip("*"))
                c = int(right)
                commands.append({'A': a, 'B': b, 'C': c})
    return commands

def machine_code(command_list, path):
    bytes_arr = b''
    for line in command_list:
        command_bits = 0
        size = 0
        command_bits |= (line['A']&((1<<4)-1))<<0
        command_bits |= (line['B']&((1<<11)-1))<<4
        if(line['A'] == a_sub):
            size = 5
            command_bits |= (line['C']&((1<<11)-1))<<15
            command_bits |= (line['D']&((1<<11)-1))<<26
        elif(line['A'] == a_read):
            size = 5
            command_bits |= (line['C']&((1<<14)-1))<<15
            command_bits |= (line['D']&((1<<11)-1))<<29
        elif(line['A'] == a_write):
            size = 4
            command_bits |= (line['C']&((1<<11)-1))<<15
        elif(line['A'] == a_const):
            size = 4
            command_bits |= (line['C']&((1<<11)-1))<<15
        bytes_arr += command_bits.to_bytes(size,byteorder="little")
    with open(path, "wb") as f:
        f.write(bytes_arr)
    print(f'Размер двоичного файла: {len(bytes_arr)} байт')
    return bytes_arr

def test_mode(bytes_arr):
    print(", ".join(f'0x{b:02X}' for b in bytes_arr))

def start():
    args = parser()
    command_list = assemble(args)
    bytes_arr = machine_code(command_list, args.binaryfile)
    if args.test:
        test_mode(bytes_arr)

if __name__ == "__main__":
    start()
