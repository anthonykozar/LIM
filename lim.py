#!/usr/bin/env python

# lim.py

# An interpreter for the language LIM? ("Less is More?")
# designed by Anthony Kozar in August and November 2026.

# http://esolangs.org/wiki/LIM?

# Implemented by
# Anthony Kozar
# November 29, 2026

import sys
import argparse

def printerr(message, line, linenum):
    sys.stderr.write("Error: " + message + " on line " + str(linenum) + ":\n")
    sys.stderr.write("   " + line + '\n')

def parsererr(message, linenum, tokens, tokidx):
    sys.stderr.write("Error: " + message + " in line " + str(linenum+1) + ":\n")
    # print up to 10 tokens for context
    lastidx = min(tokidx + 10, len(tokens))
    sys.stderr.write("   " + " ".join(map(str, tokens[tokidx:lastidx])) + '\n')

def warning(message):
    sys.stderr.write("Warning: " + message + '\n')

# Token constants
SORT = '<'
WHILE = '>'
LSHIFT = '<<'
RSHIFT = '>>'
ASHIFT = '<<<'
POINTER = '@'

OP_TOKENS = [SORT, WHILE, LSHIFT, RSHIFT, ASHIFT]

# Tokenize one line of the program listing.
# Returns a (possibly empty) list of tokens or False if an error occurs
def tokenize(line, linenum):
    tokens = []
    curtok = ""
    # split line at whitespace and special characters
    for c in line:
        if c.isspace():
            if curtok == "":
                # discard extra whitespace and continue
                continue
            else:
                # end of current token
                tokens.append(curtok)
                curtok = ""
        elif c == '@':
            if curtok != "":
                # @ must be preceded by whitespace
                printerr("@ followed non-whitespace character", line, str(linenum))
                return False
            tokens.append(c)
            curtok = ""
        else:
            # add to current token
            curtok += c
    if curtok != "":
        tokens.append(curtok)

    # identify numbers and validate other tokens
    for i in xrange(len(tokens)):
        if tokens[i].isdigit():
            # convert numeric string to an integer
            tokens[i] = int(tokens[i])
        elif tokens[i] in OP_TOKENS or tokens[i] == POINTER:
            continue
        else:
            printerr("Ilegal token '" + tokens[i] + "'", line, str(linenum))
            return False
    
    return tokens

# Memory functions
#
# Because the program memory is unbounded, it is stored as a dictionary
# containing only the memory locations that have changed. The value of
# any location not in the dictionary is equal to the location's address.

gProgramMemory = {}

def readmemory(addr, indirect):
    if addr in gProgramMemory:
        val = gProgramMemory[addr]
    else:
        val = addr
    # do indirect addressing if requested
    if indirect:
        if val in gProgramMemory:
            val = gProgramMemory[val]
        # else: val = val

    return val

def writememory(addr, indirect, value):
    # do indirect addressing if requested
    if indirect:
        if addr in gProgramMemory:
            addr = gProgramMemory[addr]
        # else: addr = addr
    gProgramMemory[addr] = value

# Stack functions

# Parsing functions

# A statement structure is a tuple (statement-type, list-of-memrefs).
# The statement-type is one of SORT, WHILE, LSHIFT, RSHIFT, or ASHIFT.
# list-of-memrefs is a list of memory references, each of which is a
# pair (address, indirect?) where address is a non-negative integer
# and indirect? is a boolean (True for indirect addressing or False for
# direct addressing).

def nextmemref(program, linenum, ip):
    newip = ip
    try:
        tok = program[linenum][ip]
        # check for '@'
        if tok == POINTER:
            indirect = True
            newip += 1
            tok = program[linenum][newip]
        else:
            indirect = False
        # check for an integer address
        if type(tok) == int:
            memref = (tok, indirect)
            newip += 1
            return (memref, linenum, newip)
        else:
            parsererr("Unexpected token " + tok, linenum, program[linenum], newip)
            return (False, linenum, ip)

    except IndexError:
        parsererr("Unexpected end of line", linenum, program[linenum], ip)

    return (False, linenum, ip)

def nextstatement(program, linenum, ip):
    stmttype = None
    memrefs = []
    # get the operand before the operator
    mref, linenum, ip = nextmemref(program, linenum, ip)
    if mref:
        memrefs.append(mref)
    else:
        return (False, linenum, ip)

    # get the operator
    try:
        stmttype = program[linenum][ip]
        if not stmttype in OP_TOKENS:
            parsererr("Expected an operator token but found " + stmttype, linenum, program[linenum], ip)
            return (False, linenum, ip)
    except IndexError:
        parsererr("Expected an operator token but found end of line", linenum, program[linenum], ip)
    ip += 1
    
    # get the operand after the operator
    mref, linenum, ip = nextmemref(program, linenum, ip)
    if mref:
        memrefs.append(mref)
    else:
        return (False, linenum, ip)
    
    # check for additional sort operands
    while ip < len(program[linenum]) and program[linenum][ip] == SORT:
        mref, linenum, ip = nextmemref(program, linenum, ip+1)
        if mref:
            memrefs.append(mref)
        else:
            return (False, linenum, ip)

    return ((stmttype, memrefs), linenum, ip)
    
def execute(program, trace = False):
    linenum = 0
    ip = 0 # instruction pointer
    done = False
    while not done:
        statemt, linenum, ip = nextstatement(program, linenum, ip)
        if not statemt:
            done = True
        if trace:
            print statemt

        '''
        # execute the current step
        instrcode = instr[ICODE]
        if instr[ICODE] == iSTOP:
            done = True
        
        elif instr[ICODE] == iGOTO:
            curstep = instr[ARG1]
        
        elif instr[ICODE] == iSWAP:
            # get the target steps
            target1 = instr[ARG1]
            target2 = instr[ARG2]
            (stepnum1, instr1) = preparestep(findstep(target1, program), target1)
            (stepnum2, instr2) = preparestep(findstep(target2, program), target2)
            # swap them in the program's numbered steps
            steps[target1] = instr2
            steps[target2] = instr1
            curstep += 1
        
        elif instr[ICODE] == iOUTP:
            if outformat == outINTEGER:
                print instr[ARG1]
            elif outformat == outASCII:
                if instr[ARG1] >= 0 and instr[ARG1] <= 127:
                    sys.stdout.write(chr(instr[ARG1]))
                else:
                    warning("ASCII char value %d out of range." % instr[ARG1])
            elif outformat == outUNICODE:
                if instr[ARG1] >= 0 and instr[ARG1] <= 65534:
                    sys.stdout.write(unichr(instr[ARG1]))
                else:
                    warning("Unicode char value %d out of range." % instr[ARG1])
            curstep += 1
        '''

        # when the end of line is reached, check for any loops
        if ip >= len(program[linenum]):
            
            # no more loops to finish, so advance to the next line
            linenum += 1
            ip = 0
            if linenum >= len(program):
                done = True
    
    return done

# Expects a tuple of the form (instruction code, arg1, arg2)
def printinstruction(instr):
    if instr[ICODE] == iSTOP:
        print STOP
    elif instr[ICODE] == iGOTO:
        print GO, TO, instr[ARG1]
    elif instr[ICODE] == iSWAP:
        print SWAP, instr[ARG1], instr[ARG2]
    elif instr[ICODE] == iOUTP:
        print OUTPUT, instr[ARG1]

# MAIN program

# Exit constants
EXIT_OK = 0
EXIT_TOKEN_ERR = 3
EXIT_PARSE_ERR = 4

# set up commandline argument handling
parser = argparse.ArgumentParser(description="An interpreter for the language LIM?")
parser.add_argument("program", help="filename of the LIM? program to run")
parser.add_argument("-c", "--check", help="check program syntax and exit", action="store_true")
parser.add_argument("-t", "--trace", help="trace program execution", action="store_true")
args = parser.parse_args()

# read program file and tokenize it one line at a time
f = open(args.program)
try:
    linenum = 1
    tokenlines = []
    for line in f:
        tokens = tokenize(line, linenum)
        if not tokens and type(tokens) is bool:
            sys.exit(EXIT_TOKEN_ERR)
        # print tokens
        # store each line of tokens separately
        tokenlines.append(tokens)
        linenum += 1
finally:
    f.close()

# parse tokens and "compile" program
'''
program = parse(alltokens)
if not program and type(program) is bool:
    sys.stderr.flush()
    sys.exit(EXIT_PARSE_ERR)
# print program
'''

# run the program with the specified options
execute(tokenlines, args.trace)
sys.exit(EXIT_OK)
