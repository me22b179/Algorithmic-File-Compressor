class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq


class MinHeap:
    def __init__(self):
        self.heap = []

    def insert(self, node):
        self.heap.append(node)
        self._heapify_up(len(self.heap) - 1)

    def extract_min(self):
        if not self.heap:
            return None
        root = self.heap[0]
        last = self.heap.pop()
        if self.heap:
            self.heap[0] = last
            self._heapify_down(0)
        return root

    def size(self):
        return len(self.heap)

    def _heapify_up(self, index):
        while index > 0 and self.heap[index].freq < self.heap[(index - 1) // 2].freq:
            self.heap[index], self.heap[(index - 1) // 2] = self.heap[(index - 1) // 2], self.heap[index]
            index = (index - 1) // 2

    def _heapify_down(self, index):
        smallest = index
        left = 2 * index + 1
        right = 2 * index + 2

        if left < self.size() and self.heap[left].freq < self.heap[smallest].freq:
            smallest = left
        if right < self.size() and self.heap[right].freq < self.heap[smallest].freq:
            smallest = right
        if smallest != index:
            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            self._heapify_down(smallest)


class HuffmanCoding:
    def __init__(self):
        self.codes = {}
        self.reverse_codes = {}

    def _frequency_dict(self, text):
        freq = {}
        for ch in text:
            freq[ch] = freq.get(ch, 0) + 1
        return freq

    def _build_tree(self, freq):
        heap = MinHeap()
        for char, f in freq.items():
            heap.insert(Node(char, f))

        while heap.size() > 1:
            left = heap.extract_min()
            right = heap.extract_min()
            merged = Node(None, left.freq + right.freq)
            merged.left = left
            merged.right = right
            heap.insert(merged)

        return heap.extract_min()

    def _generate_codes(self, root, current=""):
        if root is None:
            return
        if root.char is not None:
            self.codes[root.char] = current
            self.reverse_codes[current] = root.char
        self._generate_codes(root.left, current + "0")
        self._generate_codes(root.right, current + "1")

    def compress(self, input_file, output_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            text = f.read()

        freq = self._frequency_dict(text)
        root = self._build_tree(freq)
        self._generate_codes(root)

        encoded = ''.join(self.codes[ch] for ch in text)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("CHARACTER | FREQUENCY | BINARY CODE\n")
            f.write("-------------------------------------\n")
            for char in sorted(freq.keys(), key=lambda c: (-freq[c], c)):
                fr = freq[char]
                code = self.codes[char]
                display = repr(char)[1:-1]
                f.write(f"{display:<9} | {fr:^9} | {code}\n")

            f.write("\n---\n")  # Separator before actual encoded string
            f.write(encoded)

        print(f"Compressed {input_file} -> {output_file}")

    def decompress(self, input_file, output_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        freq = {}
        i = 2  # Skip header
        while i < len(lines):
            line = lines[i].strip()
            if line == "":
                i += 1
                continue
            if line.startswith("---"):
                break
            parts = line.split('|')
            if len(parts) == 3:
                char = eval(f"'{parts[0].strip()}'")
                count = int(parts[1].strip())
                freq[char] = count
            i += 1

        i += 1  # line after '---'
        encoded = ''.join(line.strip() for line in lines[i:])

        root = self._build_tree(freq)
        self._generate_codes(root)

        current_code = ""
        decoded = ""
        for bit in encoded:
            current_code += bit
            if current_code in self.reverse_codes:
                decoded += self.reverse_codes[current_code]
                current_code = ""

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(decoded)

        print(f"Decompressed {input_file} -> {output_file}")


if __name__ == "__main__":
    hc = HuffmanCoding()
    hc.compress("sample.txt", "compressed.huff")
    hc.decompress("compressed.huff", "decompressed.txt")
