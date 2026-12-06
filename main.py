def count_symbols(text):
    rates = {}
    for symbol in text:
        if symbol in rates:
            rates[symbol] += 1
        else:
            rates[symbol] = 1
    return rates


def make_tree(rates):
    nodes = []
    for symbol in rates:
        nodes.append([rates[symbol], symbol, None, None])
    while len(nodes) > 1:
        nodes.sort(key=lambda item: (item[0], str(item[1])))
        left = nodes.pop(0)
        right = nodes.pop(0)
        nodes.append([left[0] + right[0], None, left, right])
    return nodes[0] if nodes else None


def make_codes(tree):
    codes = {}

    def visit(node, prefix):
        if node[1] is not None:
            codes[node[1]] = prefix if prefiфx else "0"
            return
        visit(node[2], prefix + "0")
        visit(node[3], prefix + "1")

    if tree is not None:
        visit(tree, "")
    return codes


def encode(text):
    rates = count_symbols(text)
    codes = make_codes(make_tree(rates))
    packed = bytearray()
    buffer = 0
    bit_count = 0
    for symbol in text:
        for bit in codes[symbol]:
            buffer = (buffer << 1) | int(bit)
            bit_count += 1
            if bit_count == 8:
                packed.append(buffer)
                buffer = 0
                bit_count = 0
    if bit_count:
        packed.append(buffer << (8 - bit_count))
    return rates, bytes(packed)


def decode(rates, packed):
    tree = make_tree(rates)
    if tree is None:
        return ""
    if tree[1] is not None:
        return tree[1] * rates[tree[1]]
    text = []
    node = tree
    total_symbols = sum(rates.values())
    for byte in packed:
        for shift in range(7, -1, -1):
            if len(text) == total_symbols:
                return "".join(text)
            bit = (byte >> shift) & 1
            node = node[2] if bit == 0 else node[3]
            if node[1] is not None:
                text.append(node[1])
                node = tree
    if len(text) != total_symbols or node is not tree:
        raise ValueError("compressed data is incomplete")
    return "".join(text)


def write_compressed(filename, rates, packed):
    with open(filename, "wb") as file:
        file.write(b"HUFFMAN-DICT-2\n")
        for symbol in sorted(rates):
            line = str(ord(symbol)) + " " + str(rates[symbol]) + "\n"
            file.write(line.encode("ascii"))
        file.write(b"END-DICTIONARY\n")
        file.write(packed)


def read_compressed(filename):
    with open(filename, "rb") as file:
        data = file.read()
    marker = b"END-DICTIONARY\n"
    end = data.find(marker)
    if not data.startswith(b"HUFFMAN-DICT-2\n") or end < 0:
        raise ValueError("not a Huffman compressed file")
    header = data[len(b"HUFFMAN-DICT-2\n"):end].decode("ascii")
    rates = {}
    for line in header.splitlines():
        parts = line.split()
        if len(parts) != 2:
            raise ValueError("invalid frequency dictionary")
        symbol = chr(int(parts[0]))
        rate = int(parts[1])
        if rate <= 0 or symbol in rates:
            raise ValueError("invalid frequency dictionary")
        rates[symbol] = rate
    packed = data[end + len(marker):]
    return rates, packed


def encode_file(input_name, output_name):
    with open(input_name, "r", encoding="utf-8", newline="") as file:
        text = file.read()
    rates, packed = encode(text)
    write_compressed(output_name, rates, packed)
    print("Encoded", len(text), "symbols into", len(packed), "bytes")


def decode_file(input_name, output_name):
    rates, packed = read_compressed(input_name)
    text = decode(rates, packed)
    with open(output_name, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    print("Decoded", len(packed), "bytes into", len(text), "symbols")


while True:
    print("Huffman coding")
    mode = input("Enter mode (encode/decode): ").strip().lower()
    input_name = input("Enter input filename: ").strip()
    output_name = input("Enter output filename: ").strip()
    if not input_name or not output_name or input_name == output_name:
        print("Input and output filenames must be different and non-empty.")     
    try:
        if mode == "encode":
            encode_file(input_name, output_name)
        elif mode == "decode":
            decode_file(input_name, output_name)
        else:
            print("Mode must be encode or decode.")
    except (OSError, ValueError) as error:
        print("Error:", error)




