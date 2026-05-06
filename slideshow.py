import cv2
from pathlib import Path
from argparse import ArgumentParser, Namespace, ArgumentError
import random, sys
from modules.transitioner import Transitioner

def get_images( d:Path, shuffle:bool ) -> list[Path]:
    ims = [ i for i in d.iterdir() if i.suffix.lower() in ['.jpg', '.jpeg', '.png'] ]
    if shuffle: random.shuffle(ims)
    return ims

def parse_arguments() -> Namespace:
    a = ArgumentParser(description="Optional usage - provide arguments.txt file and run without arguments")
    a.add_argument('--directory', type=Path, required=True, help="Where to load the images from")
    a.add_argument('--shuffle', action='store_true', help="Shuffle images each time around")
    a.add_argument('--seconds', type=int, default=30, help="Display each image for this number of seconds")
    a.add_argument('--t_time', type=float, default=0.25, help="Transition time in seconds (--t_time is in addition to --seconds)")
    a.add_argument('--t_steps', type=int, default=20, help="Steps in transition")
    a.add_argument('--display', type=int, default=0)

    if len(sys.argv)==1:
        if (arguments_file:=Path(__file__).parent / 'arguments.txt').exists():
            print(f"Loading arguments from {arguments_file}")
            with open(arguments_file,'r') as fh:
                lines = fh.readlines()
                frags = [ frag.strip() for line in lines for frag in line.split("=") if (line and not line[0]=='#' and frag.strip()) ]
                return a.parse_args( frags )
        else:
            raise ArgumentError(None, f"No arguments provided, and {arguments_file} not found")
    else:
        return a.parse_args()

def main():
    args = parse_arguments()
    t = Transitioner(args)
    try:
        while True:
            for im in get_images(args.directory, args.shuffle):
                t.transition_to(im)
                cv2.waitKey(delay=1000*args.seconds)
    finally:
        cv2.destroyAllWindows()

if __name__=='__main__': main()
