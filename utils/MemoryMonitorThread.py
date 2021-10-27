from threading import Thread
import psutil
from time import sleep


class MemoryMonitorThread(Thread):
    def __init__(self, sleep_interval=10):
        Thread.__init__(self)
        self.sleep_interval = sleep_interval
        self.stopped = False

    def run(self):
        while not self.stopped:

            psusage = psutil.virtual_memory()
            print(f"psutil memory usage: {psusage}")

            sleep(self.sleep_interval)

# monitor = MemoryMonitorThread()
# monitor.start()
