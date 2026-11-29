# LIM? (Less is More?)

LIM? is a small language with just a few types of statements based on comparisons and bit shifts.

## Syntax

The only tokens are '<', '>', '<<', '>>', '<<<', '@', and non-negative integer literals (base 10). Statements each contain three or more tokens and all tokens within a statement must be separated by spaces. As  an exception, the '@' token can be followed immediately by an integer without any spaces between them. (E.g. '@24')

Statements must be separated by spaces or newlines. Multiple statements are allowed on each line but a single statement cannot be split across multiple lines.

### Grammar

_[BNF grammar here]_

## Memory model and addressing

LIM? has an unbounded memory array with locations that are numbered consecutively from 0. Each location can store one unbounded non-negative integer. At program start, each location contains its own address (i.e. location 0 has value 0, location 1 has value 1, etc.)

A memory location can be accessed directly with just the integer that is its address. E.g. The statement "15 < 32" will use the values stored in locations 15 & 32. A memory location can also be accessed indirectly if its address is stored in another location. E.g. If location 15 contains 112, then the first argument of "@ 15 < 32" will be the value stored in location 112.

## Statements

LIM? has only five types of statements defined below. The letters _a_, _b_, and _z_ represent memory addresses, either direct addresses such as "15" or indirect addresses such as "@21".

### Sorting

_a_ < _b_ < ... < _z_

Sort the values in two or more memory locations into ascending order then write them back to memory in the new order. Memory locations are written sequentially from left to right. If the same memory location is referenced more than once in the statement, the rightmost occurrence will determine the final value.

E.g. 12 < 5 < 9 sorts the values in memory locations 12, 5, and 9 then writes the smallest value to location 12, the next smallest value to location 5 and the largest value to location 9. If this is the first statement in a program, then after it executes location 12 will contain 5, location 5 will contain 9, and location 9 will contain 12.

E.g. If the value of location 2 is greater than location 5, then 2 < 5 < 2 will effectively copy the value in location 2 to location 5. If the value of location 2 is less than location 5, then 2 < 5 < 2 will effectively swap the values in locations 2 and 5.

### Shifting

_a_ << _b_

Shift the bits of the value in location _a_ by n places to the left where n is the value in location _b_, filling empty places with 0. (I.e. a = a*2^n).

_a_ >> _b_

Shift the bits of the value in location _a_ by n places to the right where n is the value in location _b_, discarding the rightmost n bits (I.e. a = a/2^n).

_a_ <<< _b_

Shift the bits of the value in location _a_ by n places to the left where n is the value in location _b_, filling empty places with 1. (I.e. a = a*2^n + 2^n - 1).

### Looping

_a_ > _b statements_

While the value in location _a_ is greater than the value in location _b_, execute all statements following _a_ > _b_ until the end of the line. Repeat until the condition is false.

Loops can be nested only on the same line. Each time that a new loop is encountered, its condition is evaluated. If the loop condition is true, its position in the program is pushed onto a stack and execution continues with the first statement after the loop condition. If the loop condition is false, then execution skips to the end of the current line.

When execution reaches the end of the current program line, the loop condition at the position on the top of the stack is evaluated. If the loop condition is true, then execution continues with the first statement after the loop condition. If the loop condition is false, the position on the top of the stack is popped and the loop condition at the position on the new top of the stack is evaluated. This is repeated either until some condition evaluates to true or until the stack is empty. If the stack becomes empty while checking previous loop conditions, then execution continues on the next line.

_Alternative: Instead of every loop extending to the end of the line, the token '>>>' could be used to mark the end of a loop. This would allow if/else structures inside of while loops which would otherwise not be possible (??)._

## Programs

Calculate powers of 2 up to 2^10:

    0 <<< 1
    1024 > 0 0 << 1

Calculate triangular numbers less than 100 as exponents of 2, storing each number in a different location:

    0 <<< 1
    0 << 1
    5 >> 1
    3 >> 1
    3 << 100
    4 << 1
    3 > 0 @4 >> 20 0 < @4 < 0 4 << 1 5 << 1 5 < 2 < 5 2 > 1 0 << 1 2 >> 1

Hello World (Stores the ASCII values of the string "Hello World!" into memory locations 0 thru 12).

    12 < 0
    72 < 0
    101 < 1
    108 < 2 < 108
    108 < 3 < 108
    111 < 4 < 111
    32 < 5
    87 < 6
    111 < 7
    114 < 8
    108 < 9
    100 < 10
    33 < 11
