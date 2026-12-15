from django.core.management.base import BaseCommand
from core import mongo
import pandas as pd

class Command(BaseCommand):
    help = "Seeds a business dataset suitable for Random Forest training"
    def handle(self, *args, **kwargs):
        if mongo.all_items("datasets"):
            self.stdout.write("Data already exists."); return
        rows=[]
        for i in range(40):
            spend=1200+i*95; leads=35+(i*7)%60; satisfaction=60+(i*3)%38
            rows.append({"marketing_spend":spend,"qualified_leads":leads,"customer_satisfaction":satisfaction,"channel":["Search","Social","Partner"][i%3],"growth_outcome":"High" if leads+satisfaction/2>78 else "Watch"})
        frame=pd.DataFrame(rows)
        mongo.add("datasets",{"name":"Startup Growth Signals (Demo)","columns":list(frame.columns),"rows":len(frame),"data":frame.to_json(orient="records"),"size":0})
        self.stdout.write(self.style.SUCCESS("Demo dataset created. Train it from the Models page."))
