import logging
import os

SCRIPT_PATH = os.path.dirname(__file__)
logging.basicConfig(
    filename=os.path.join(SCRIPT_PATH, 'logs.txt'),
    level=logging.INFO,
    filemode='w',
    format='%(levelname)s -- %(asctime)s -- %(message)s'
)
