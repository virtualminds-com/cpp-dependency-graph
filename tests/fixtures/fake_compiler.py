import sys


# A stand-in for clang used by tests. Two control arguments drive it, injected
# into the compile_commands.json command:
#   --fake-argv <file>  dump the remaining (real compiler) arguments here
#   --fake-tree <file>  read an include tree (clang -H format) and print it to
#                       stderr, just like clang -H would
# The control arguments are stripped before dumping, so the recorded argv shows
# exactly what the scanner passed as compiler options.
def _extract(args, flag):
    value = None
    rest = []
    i = 0
    while i < len(args):
        if args[i] == flag:
            value = args[i + 1]
            i += 2
            continue
        rest.append(args[i])
        i += 1
    return value, rest


def main():
    args = sys.argv[1:]
    argv_file, args = _extract(args, '--fake-argv')
    tree_file, args = _extract(args, '--fake-tree')
    if argv_file:
        with open(argv_file, 'w') as f:
            f.write('\n'.join(args))
    if tree_file:
        with open(tree_file) as f:
            sys.stderr.write(f.read())


if __name__ == '__main__':
    main()
