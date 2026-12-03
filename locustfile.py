import os
from locust import HttpUser, task, between, LoadTestShape

class Shopper(HttpUser):
    wait_time = between(1, 2)

    @task(3)
    def home(self):
        self.client.get("/")

    @task(2)
    def product(self):
        self.client.get("/product/OLJCESPC7Z")

class Shape(LoadTestShape):
    mode = os.environ.get("MODE", "load")

    def tick(self):
        t = self.get_run_time()
        if t > 600:
            return None                      # stop after 10 minutes
        if self.mode == "load" and t > 180:
            return (100, 10)                 # load step at minute 3
        return (20, 5)                       # baseline