import numpy as np
import cv2
import screeninfo
from PIL import Image
from pathlib import Path
from typing import Callable
import random

class Transitioner:

    def __init__(self, args):
        self.current_image:np.ndarray|None = None
        self.alphas:list[float] = [ i/args.t_steps for i in range(1, args.t_steps+1) ]
        self.delay:int   = int(1000*args.t_time/args.t_steps)
        self.window_name = 'projector'
        self.setup(args.display)

        self.transitions:dict[str,Callable] = {
            "fade" : self.fade_to
        }

    def random_transition(self) -> str:
        return random.choice([t for t in self.transitions])

    def transition_to(self, im:Path, using:str|None=None):
        using = using if (using and using in self.transitions) else self.random_transition()
        self.transitions[using](self.load_image(im))

    def fade_to(self, new_image:np.ndarray):
        if self.current_image is None: self.current_image = new_image
        for alpha in self.alphas:
            blended = cv2.addWeighted(self.current_image, 1-alpha, new_image, alpha, 0)
            cv2.imshow(self.window_name, cv2.cvtColor(blended, cv2.COLOR_RGB2BGR))
            cv2.waitKey(delay=self.delay)
        self.current_image = new_image

    def load_image(self, im:Path) -> np.ndarray:
        image = Image.open(im).convert('RGB')

        scale = min(self.screen.width/image.width, self.screen.height/image.height)
        target_w = 2*(int(image.width *scale)//2)
        target_h = 2*(int(image.height*scale)//2)
        image = image.resize(size=[target_w, target_h])

        image_np  = np.asarray(image)
        screen_np = np.zeros((self.screen.height,self.screen.width,3), dtype=image_np.dtype)

        xoff = (self.screen.width  - image.width )//2
        yoff = (self.screen.height - image.height)//2
        screen_np[yoff:(-yoff if yoff else None),xoff:(-xoff if xoff else None),:] = image_np

        return screen_np

    def setup(self, display:int):
        self.screen = screeninfo.get_monitors()[display]
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.moveWindow(self.window_name, self.screen.x - 1, self.screen.y - 1)
        cv2.setWindowProperty(self.window_name, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)