import json, unittest, threading, urllib.request, urllib.error
from app import make_server,Translator,Rooms
class Contract(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=make_server(port=0,translator=Translator());cls.root=f'http://127.0.0.1:{cls.server.server_port}';threading.Thread(target=cls.server.serve_forever,daemon=True).start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close()
 def post(self,path,data,expected=200):
  req=urllib.request.Request(self.root+'/api/'+path,data=json.dumps(data,ensure_ascii=False).encode(),headers={'Content-Type':'application/json','Origin':self.root});
  try:r=urllib.request.urlopen(req,timeout=90)
  except urllib.error.HTTPError as e:r=e
  self.assertEqual(r.status,expected);return json.load(r)
 def test_live_models_bidirectional_and_room(self):
  c=self.post('create',{});r=c['room'];ru={'room':r,'token':c['tokens']['ru']};he={'room':r,'token':c['tokens']['he']};
  cases=[('ru','Здравствуйте, мне нужно отремонтировать кран. Дом 14, квартира 6.'),('he','אפשר להגיע מחר בשעה 10:30?'),('ru','Выезд стоит 180 шекелей, детали оплачиваются отдельно.'),('he','לא ביום שלישי, אלא ביום חמישי.'),('ru','Повторите, пожалуйста, номер дома. Я не расслышал.')]
  seq=0
  for lang,text in cases:
   a,b=(ru,he) if lang=='ru' else (he,ru);d=self.post('prepare',{**a,'text':text}); self.assertEqual(d['source'],text);self.assertTrue(d['translation']);self.assertRegex(d['translation'],r'[\u0590-\u05ff]' if lang=='ru' else r'[А-Яа-я]'); self.assertEqual(self.post('poll',{**b,'after':seq})['messages'],[])
   if d['number_warning']:self.post('send',{**a,'id':d['id']},400)
   seq+=1; msg=self.post('send',{**a,'id':d['id'],'confirmed':True});self.assertEqual(msg['seq'],seq);self.assertEqual(self.post('poll',{**b,'after':seq-1})['messages'][0],msg);self.post('send',{**a,'id':d['id'],'confirmed':True},400); print(json.dumps({'input':text,'output':d['translation'],'digits_warning':d['number_warning'],'seconds':d['model_seconds']},ensure_ascii=False),flush=True)
  self.post('poll',{'room':r,'token':'invalid'},403);self.post('close',ru);self.post('poll',he,403)
 def test_digit_guard_and_back_translation(self):
  class Stub:
   def translate(self,lang,text):return "מספר 24" if lang=="ru" else "Номер 24"
  rs=Rooms();room=rs.create();rid=room["room"];tok=room["tokens"]["ru"]
  d=rs.prepare(rid,tok,"Номер 14",Stub());self.assertTrue(d["number_warning"]);self.assertEqual(d["back_translation"],"Номер 24")
  with self.assertRaises(ValueError):rs.send(rid,tok,d["id"],False)
  self.assertEqual(rs.send(rid,tok,d["id"],True)["seq"],1)
 def test_static_pages(self):
  for path,fragment in [('/','VoiceBridge'),('/app.js','SpeechRecognition'),('/style.css','max-width')]:
   with urllib.request.urlopen(self.root+path) as response:self.assertEqual(response.status,200);self.assertIn(fragment,response.read().decode())
 def test_cross_room_and_invalid(self):
  a=self.post('create',{});b=self.post('create',{});self.post('poll',{'room':a['room'],'token':b['tokens']['ru']},403);self.post('prepare',{'room':a['room'],'token':a['tokens']['ru'],'text':' '},400)
if __name__=='__main__':unittest.main(verbosity=2)
