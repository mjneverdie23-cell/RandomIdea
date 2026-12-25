/** Short remarks in Bergen dialect, with a translation for everybody else. */
export const LINES = {
  bump: ['Se deg for! (Watch it!)', 'Hallaien, ro deg ned! (Hey, calm down!)', 'Ka driver du med? (What are you doing?)', 'Unnskyld?! (Excuse me?!)', 'Ikkje dytt! (Don\'t push!)'],
  dodge: ['Er du heilt sprø?! (Are you mad?!)', 'Lær deg å kjøre! (Learn to drive!)', 'Herregud! (Good grief!)', 'Dette e gågaten, din tufs! (This is a pedestrian street, you fool!)', 'Oi oi oi!'],
  scooter: ['Desse sparkesyklene, altså... (These scooters, honestly...)', 'Ta deg ein buss! (Take a bus!)', 'Ikkje på fortauet! (Not on the pavement!)'],
  flee: ['Hjelp!', 'Ring politiet! (Call the police!)', 'Løp! (Run!)', 'Ka skjer?! (What is happening?!)'],
  jacked: ['Hallo, det e min bil! (Hey, that is my car!)', 'Bilen min! (My car!)', 'Kom tebake med den! (Bring that back!)'],
  fight: ['No fekk du det, din tulling! (Now you will get it, you fool!)', 'Kom an! (Come on!)', 'Ikkje rør meg! (Don\'t touch me!)'],
  chat: ['Det regnet på Fløyen i dag igjen. (Rain on Fløyen again today.)', 'I dag slapp vi regnet, sånn nesten. (No rain today, almost.)', 'Brann slår alle i år, eg lover! (Brann will beat everyone this year, I promise!)', 'Eg skal bare ha meg en skillingsbolle. (I am just getting a cinnamon bun.)', 'E du bergenser, eller? (Are you from Bergen, then?)', 'Bybanen e forsinket, sjølvsagt. (The light rail is late, of course.)', 'Ska vi ta Stoltzekleiven i kveld? (Shall we do the Stoltzekleiven steps tonight?)', 'Paraplyen holdt i ti minutter. (The umbrella lasted ten minutes.)', 'Fisketorget e bare for turister. (The fish market is only for tourists.)', 'Eg e ikkje fra Norge, eg e fra Bergen! (I am not from Norway, I am from Bergen!)'],
  copStop: ['Stopp! Politi!', 'Hendene opp! (Hands up!)', 'Stå stille! (Stand still!)', 'Du e arrestert! (You are under arrest!)'],
  copShoot: ['Væpnet politi! Slipp våpenet! (Armed police! Drop the weapon!)', 'Kast våpenet! (Drop the weapon!)'],
};
export const pick = <T>(a: T[]): T => a[Math.random() * a.length | 0];
