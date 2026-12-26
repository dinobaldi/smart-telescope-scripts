"""
Run Siril (free, https://siril.org) from Python, on Windows, macOS and Linux.

Author: Dino Baldi - MIT license
"""
import os
import shutil
import subprocess

PLACES = (r"C:\Program Files\Siril\bin\siril-cli.exe",
          "/Applications/Siril.app/Contents/MacOS/siril-cli",
          "/Applications/Siril.app/Contents/MacOS/Siril",
          "/usr/bin/siril-cli", "/usr/local/bin/siril-cli", "/opt/homebrew/bin/siril-cli")

# Siril sometimes reports an error only in the text, and leaves with code 0
ERRORS = ("Script execution failed", "Plate solving failed", "No image selected",
          "Unknown command", "Reference image was not platesolved")


def find_siril(given=None):
    """Path of siril-cli, the version of Siril without windows."""
    for candidate in (given, os.environ.get("SIRIL"), shutil.which("siril-cli"), *PLACES):
        if candidate and os.path.exists(candidate):
            return candidate
    raise SystemExit("I cannot find siril-cli. Install Siril 1.4 from https://siril.org, or tell me "
                     "where it is with --siril.")


def add_siril_options(parser):
    parser.add_argument("--siril", help="path of siril-cli, if not in the usual place")
    parser.add_argument("--catalog", help="folder with the Gaia catalogues (see siril_catalogs.py)")
    parser.add_argument("--sensor", help='for SPCC, e.g. "ZWO Seestar S50" (names: command spcc_list in Siril)')
    parser.add_argument("--filter", help='for SPCC, e.g. "UV/IR Block" or "ZWO Seestar LP"')
    parser.add_argument("--memory", type=float, default=0.5, help="part of the free memory for Siril (default 0.5)")
    parser.add_argument("--cpu", type=int, default=max(1, (os.cpu_count() or 2) - 2),
                        help="cores for Siril (default: all but two, so you can still use the computer)")


def quote(path):
    """Siril wants forward slashes, also on Windows."""
    return '"' + os.path.abspath(path).replace("\\", "/") + '"'


def option(name, path):
    """An option with a path. The quotes go around the WHOLE option: written as
    -out="path" they would be taken as part of the name."""
    return f'"-{name}={quote(path)[1:-1]}"'


def colour_methods(siril, args):
    """Ways of calibrating the colours, from the most precise: [(name, commands)]."""
    methods = []
    if siril.catalog and args.sensor:
        # SPCC knows how your sensor and your filter see the real spectrum of
        # hundreds of Gaia stars: the most honest colours you can get
        optical = f' "-oscfilter={args.filter}"' if args.filter else ""
        methods.append(("SPCC", ["platesolve", f'spcc "-oscsensor={args.sensor}"{optical} '
                                 '"-whiteref=Average Spiral Galaxy" -catalog=localgaia']))
    # PCC only compares the colour index of the stars, so it does not need to know
    # the sensor. First the catalogue on the disk, then the archives on the
    # internet: they have bad days, that is why there are two.
    if siril.catalog:
        methods.append(("PCC, local catalogue", ["platesolve", "pcc -catalog=localgaia"]))
    return methods + [("PCC", ["platesolve", "pcc"]),
                      ("PCC with Gaia", ["platesolve -catalog=gaia", "pcc -catalog=gaia"])]


class Siril:
    def __init__(self, folder, args, dry_run=False):
        self.folder, self.dry_run = os.path.abspath(folder), dry_run
        self.program = None if dry_run else find_siril(args.siril)
        os.makedirs(self.folder, exist_ok=True)
        lines = ["requires 1.4.0", f"setmem {args.memory:g}", f"setcpu {args.cpu}", "setext fit", "set32bits"]
        self.catalog = None
        if args.catalog:
            stars = os.path.join(args.catalog, "siril_cat_healpix8_astro.dat")
            if os.path.exists(stars) or dry_run:
                self.catalog = args.catalog
                lines += [f"set core.catalogue_gaia_astro={os.path.abspath(stars)}".replace("\\", "/"),
                          f"set core.catalogue_gaia_photo={os.path.abspath(os.path.join(args.catalog, 'spcc'))}"
                          .replace("\\", "/")]
            else:
                print(f"No Gaia catalogue in {args.catalog}: I go on without it")
        self.header = "\n".join(lines) + f"\ncd {quote(self.folder)}\n"

    def run(self, name, commands):
        """Write name.ssf, run it, keep name.log. Returns True if all went well.

        The script stays in the folder: you can open it, change a number and run
        it again from the Siril window. It is the best way to learn.
        """
        script = os.path.join(self.folder, name + ".ssf")
        with open(script, "w", encoding="utf-8") as f:
            f.write(self.header + commands.strip() + "\n")
        if self.dry_run:
            return True
        # Siril speaks the language of the computer, but I have to recognise its
        # error messages: so I ask it to speak English
        english = {**os.environ, "LANGUAGE": "en", "LC_ALL": "C" if os.name != "nt" else "en_US.UTF-8"}
        with open(os.path.join(self.folder, name + ".log"), "w", encoding="utf-8") as log:
            code = subprocess.run([self.program, "-d", self.folder, "-s", script],
                                  stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                  env=english).returncode
        # Sometimes Siril does everything and then stumbles while closing (it has
        # happened to me with two of them running together): the code is not 0
        # but the work is good. Its last words count more than the code.
        finished = "Script execution finished successfully" in self.text(name)
        return (finished or code == 0) and not self.problems(name)

    def text(self, name):
        try:
            with open(os.path.join(self.folder, name + ".log"), encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError:
            return ""

    def problems(self, name):
        return [e for e in ERRORS if e in self.text(name)]

    def path(self, name):
        return os.path.join(self.folder, name)
