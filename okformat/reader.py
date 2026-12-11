"""Чтение оригинального OpenKlest 1.1 (little-endian)."""
import struct
from dataclasses import dataclass

class FormatError(ValueError):
    pass

@dataclass(frozen=True)
class Word:
    row: int
    column: int
    direction: str
    answer: str
    question: str

@dataclass(frozen=True)
class Crossword:
    language_flag: int
    rows: int
    columns: int
    cell_size: int
    grid: tuple
    words: tuple[Word, ...]

def read_ok(data: bytes) -> Crossword:
    """Проверяет границы до чтения и не доверяет размерам из файла."""
    if len(data) > 5*1024*1024:
        raise FormatError('Файл слишком велик')
    pos = 0
    def take(n):
        nonlocal pos
        if n < 0 or n > len(data)-pos:
            raise FormatError('Обрезанный файл')
        result = data[pos:pos+n]
        pos += n
        return result
    def numbers(n, code='H'):
        return struct.unpack('<'+str(n)+code, take(n*struct.calcsize('<'+code)))
    def string(n):
        try:
            return take(n*2).decode('utf-16-le')
        except UnicodeError as e:
            raise FormatError('Некорректный UTF-16') from e
    if take(14) != b'OpenKlest-1.1~':
        raise FormatError('Неизвестный заголовок')
    lang, = numbers(1,'B')
    r,c,size = numbers(3,'I')
    if lang not in (0,1) or not (1<=r<=256 and 1<=c<=256 and 1<=size<=4096):
        raise FormatError('Недопустимые параметры сетки')
    cells = numbers(r*c)
    if any(x not in (99,120) for x in cells):
        raise FormatError('Неизвестный цвет клетки')
    grid = tuple(tuple(x==120 for x in cells[i*c:(i+1)*c]) for i in range(r))
    n, = numbers(1,'I')
    if n>2*r*c:
        raise FormatError('Слишком много слов')
    rr,cc,dd,ll = (numbers(n) for _ in range(4))
    answers = [string(k) for k in ll]
    questions = [string(k) for k in numbers(n)]
    if take(10)!=b'~OpenKlest' or pos!=len(data):
        raise FormatError('Некорректный конец файла')
    words=[]
    for y,x,d,k,a,q in zip(rr,cc,dd,ll,answers,questions):
        if d not in (104,118) or not k or y>=r or x>=c:
            raise FormatError('Некорректное слово')
        for j in range(k):
            yy,xx=y+j*(d==118),x+j*(d==104)
            if yy>=r or xx>=c or not grid[yy][xx]:
                raise FormatError('Слово вне белых клеток')
        words.append(Word(y,x,chr(d),a,q))
    return Crossword(lang,r,c,size,grid,tuple(words))
