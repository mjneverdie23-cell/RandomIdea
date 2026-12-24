"""joins the files and puts outlines from out/NAME.pts in the place of @NAME@"""
import sys, re
print(re.sub(r"@(\w+)@", lambda m: open(f"out/{m.group(1)}.pts").read(), "".join(open(f).read() for f in sys.argv[1:])))
