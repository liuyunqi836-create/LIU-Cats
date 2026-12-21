import os
if os.getenv("LIU_TEST_SESSION") != os.path.expanduser("~") or not os.path.expanduser("~").startswith("/tmp/tmp."):
    raise SystemExit("run via isolated session harness")
from engine.ui import *
app=Adw.Application(application_id='local.liuos.Probe')
app.no_timer=True
app.register(None)
window=Window(app)
window.mode.set_selected(1)
window.profile.set_selected(window.names.index('balanced'))
window.times['day'].set_text('08:10')
window.apply(None,False)
assert read(CONFIG)['day']=='08:10',window.msg.get_text()
assert read(CONFIG)['mode']=='day'
window.times['day'].set_text('29:00')
window.apply(None,False)
assert read(CONFIG)['day']=='08:10'
assert 'HH:MM' in window.msg.get_text()
window.apply(None,True)
assert read(CONFIG)==DEFAULT,window.msg.get_text()
print('GTK apply / reject / reset OK')
