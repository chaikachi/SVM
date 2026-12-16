import argparse
import xml.etree.ElementTree as element_tree

a_const = 13
a_read = 7
a_write = 5
a_sub = 12
def parser():
    parser = argparse.ArgumentParser()
    parser.add_argument('binaryfile', type = str)
    parser.add_argument('dampfile', type = str)
    parser.add_argument('value', type = str)
    return parser.parse_args()

def decode_assembler(command_memory, i):
    a = command_memory[i]&((1<<4)-1)
    if a == a_read or a == a_sub:
        size = 5
    else:
        size = 4
    command_size = int.from_bytes(command_memory[i:i+size],byteorder="little")
    command = {'A': a, 'B':(command_size>>4)&((1<<11)-1)}
    if a == a_const:
        command['C'] = (command_size>>15)&((1<<11)-1)
    elif a == a_read:
        command['C'] = (command_size>>15)&((1<<14)-1)
        command['D'] = (command_size>>29)&((1<<11)-1)
    elif a == a_write:
        command['C'] = (command_size>>15)&((1<<11)-1)
    elif a == a_sub:
        command['C'] = (command_size>>15)&((1<<11)-1)
        command['D'] = (command_size>>26)&((1<<11)-1)
    return command, size

def command_work(command, data_memory):
    a = command['A']
    if a == a_const:
        data_memory[command['B']] = command['C']
    elif a == a_read:
        address = data_memory[command['D']] + command['C']
        data_memory[command['B']] = data_memory[address]
    elif a == a_write:
        data_memory[command['C']] = data_memory[command['B']]

def save_xml(path, data_memory, start, end):
    root = element_tree.Element("memory")
    for adr in range(start, end+1):
        cell = element_tree.SubElement(root, "cell", address = str(adr))
        cell.text = str(data_memory[adr])
    tree = element_tree.ElementTree(root)
    element_tree.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)

def start():
    args = parser()
    start, end = map(int, args.value.split('-'))
    with open(args.binaryfile, 'rb') as f:
        command_memory = f.read()
    data_memory = [0] * 2048
    i = 0
    while i<len(command_memory):
        command, size = decode_assembler(command_memory, i)
        command_work(command, data_memory)
        i += size
    save_xml(args.dampfile,data_memory,start,end)

if __name__ == "__main__":
    start()
