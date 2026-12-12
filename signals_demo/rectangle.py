class Rectangle:
    def __init__(self, length: int, width: int):
        if isinstance(length, bool) or not isinstance(length, int):
            raise TypeError('length must be an int')
        if isinstance(width, bool) or not isinstance(width, int):
            raise TypeError('width must be an int')

        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}

    def __repr__(self):
        return f'Rectangle(length={self.length}, width={self.width})'
