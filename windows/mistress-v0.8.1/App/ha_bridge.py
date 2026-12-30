"""Optional reverse link: only a physical/logical stop button and generic status."""
import time,threading
from action_engine import api
BUTTON="input_button.mistress_ruhe"
STATUS="input_text.mistress_status"
class Bridge:
    def __init__(self,cfg,emit):
        self.cfg=cfg;self.emit=emit;self.state="Online";self.stop_event=threading.Event();self.thread=None
    def start(self):
        self.thread=threading.Thread(target=self.run,daemon=True);self.thread.start()
    def stop(self):self.stop_event.set()
    def run(self):
        last=None;published=None
        try:
            while not self.stop_event.is_set():
                b=api(self.cfg,"/api/states/"+BUTTON)
                if b.get("entity_id")!=BUTTON:raise RuntimeError("Ruhe-Helfer fehlt.")
                value=b.get("state")
                # First poll establishes baseline; never replay a historical press.
                if last is not None and value not in (last,"unknown","unavailable",None):self.emit("ha_stop",None)
                last=value
                if self.state!=published:
                    value=self.state
                    api(self.cfg,"/api/services/input_text/set_value",{"entity_id":STATUS,"value":value})
                    published=value
                self.stop_event.wait(5)
        except Exception:self.emit("ha_bridge_error",None)
        finally:
            try:api(self.cfg,"/api/services/input_text/set_value",{"entity_id":STATUS,"value":"Offline"})
            except Exception:pass
