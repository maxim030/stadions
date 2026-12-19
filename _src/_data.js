const S = {
  sip: { name: 'Signal Iduna Park', club: 'BORUSSIA DORTMUND', city: 'Dortmund', capacity: '81.365 plaatsen' },
  msa: { name: 'Merkur Spiel-Arena', club: 'FORTUNA DÜSSELDORF', city: 'Düsseldorf', capacity: '54.600 plaatsen' },
  vel: { name: 'Veltins-Arena', club: 'SCHALKE 04', city: 'Gelsenkirchen', capacity: '62.271 plaatsen' },
  msv: { name: 'MSV-Arena', club: 'MSV DUISBURG', city: 'Duisburg', capacity: '31.514 plaatsen' },
  bpk: { name: 'Borussia-Park', club: 'BORUSSIA MÖNCHENGLADBACH', city: 'Mönchengladbach', capacity: '54.909 plaatsen' },
  rhe: { name: 'RheinEnergieStadion', club: '1. FC KÖLN', city: 'Keulen', capacity: '50.000 plaatsen' },
  boc: { name: 'Vonovia Ruhrstadion', club: 'VFL BOCHUM', city: 'Bochum', capacity: '27.599 plaatsen', note: { nl: 'Was in verbouwing', en: 'Was under renovation', de: 'War im Umbau' } },
  mew: { name: 'MEWA ARENA', club: '1. FSV MAINZ 05', city: 'Mainz', capacity: '33.305 plaatsen' },
  lps: { name: 'Ludwigsparkstadion', club: '1. FC SAARBRÜCKEN', city: 'Saarbrücken', capacity: '16.003 plaatsen' },
  fws: { name: 'Fritz-Walter-Stadion', club: '1. FC KAISERSLAUTERN', city: 'Kaiserslautern', capacity: '49.327 plaatsen' },
  ksc: { name: 'BBBank Wildpark', club: 'KARLSRUHER SC', city: 'Karlsruhe', capacity: '34.302 plaatsen' },
  tsg: { name: 'PreZero Arena', club: 'TSG HOFFENHEIM', city: 'Sinsheim', capacity: '30.150 plaatsen' },
  tiv: { name: 'Tivoli', club: 'ALEMANNIA AACHEN', city: 'Aken', capacity: '32.960 plaatsen' }
};
const M = [
  ['27/11/2026', 'Vr', '18:30', 'VfL Bochum', '2 - 0', 'SV Darmstadt 98', 'boc', '20.239 fans', "Hofmann 81' · Taz 90+4'", '', ['https://vm.tiktok.com/ZGd447pyo/', 'https://vm.tiktok.com/ZGd44grkj/']],
  ['31/10/2026', 'Za', '13:00', '1. FC Kaiserslautern', '0 - 3', 'Hertha BSC', 'fws', '46.789 fans', '', "Grønning 17', 52' · Adewumi 59'", ['https://vm.tiktok.com/ZGd44t2MP/', 'https://vm.tiktok.com/ZGd44Ckqk/', 'https://vm.tiktok.com/ZGd44WbuU/']],
  ['19/09/2026', 'Za', '14:00', 'Alemannia Aachen', '1 - 0', 'Fortuna Düsseldorf', 'tiv', '30.083 fans', "Scepanik 10'", '', ['https://vm.tiktok.com/ZGd44bd82/', 'https://vm.tiktok.com/ZGd44gDSE/', 'https://vm.tiktok.com/ZGd44TJdR/', 'https://vm.tiktok.com/ZGd44qTqc/']],
  ['30/08/2026', 'Zo', '13:30', '1. FC Saarbrücken', '2 - 4', 'FC Hansa Rostock', 'lps', '14.600 fans', "Lee 47' · Pick 76'", "Dajaku 32' · Carstens 55' · Fatkič 60' (pen.) · Wallner 73'", ['https://vm.tiktok.com/ZGd44C6CR/', 'https://vm.tiktok.com/ZGd44T88p/']],
  ['29/08/2026', 'Za', '15:30', '1. FSV Mainz 05', '0 - 0', 'SC Paderborn 07', 'mew', 'Uitverkocht', '', '', ['https://vm.tiktok.com/ZGd44XowJ/', 'https://vm.tiktok.com/ZGd44CUeQ/', 'https://vm.tiktok.com/ZGd44Wb2w/']],
  ['15/08/2026', 'Za', '17:30', 'Borussia Dortmund', '2 - 2', 'AS Roma', 'sip', 'Uitverkocht · oefenmatch', "Ryerson 12' · Guirassy 28'", "Dybala 4' · Cristante 9'"],
  ['22/03/2026', 'Zo', '16:30', 'MSV Duisburg', '2 - 1', 'TSV 1860 München', 'msv', '24.394 fans', "Bitter 60' · Töpken 90'", "Jacobsen 69' (pen.)", ['https://vm.tiktok.com/ZGd449cAC/', 'https://vm.tiktok.com/ZGd44gwSL/']],
  ['22/03/2026', 'Zo', '13:30', 'Fortuna Düsseldorf', '2 - 5', 'Hertha BSC', 'msa', '38.391 fans', "Gechter 4' (e.d.) · Itten 54'", "Reese 18', 26' · Kownacki 44' · Winkler 45+6' · Schuler 90+4'", ['https://vm.tiktok.com/ZGd4gxM2w/', 'https://vm.tiktok.com/ZGd4g9q6D/']],
  ['28/11/2025', 'Vr', '20:30', 'Borussia Mönchengladbach', '0 - 0', 'RB Leipzig', 'bpk', '51.000 fans', '', '', 'https://vm.tiktok.com/ZGd44TmMe/'],
  ['10/05/2025', 'Za', '14:00', 'Alemannia Aachen', '4 - 2', '1. FC Saarbrücken', 'tiv', '28.000 fans', "Wiebe 33' · Gaudino 52' · Bahn 69' (pen.) · Heinz 85'", "Krüger 75' · Rabihić 90+4'", 'https://vm.tiktok.com/ZGd44EBD9/'],
  ['05/04/2025', 'Za', '13:00', 'Fortuna Düsseldorf', '1 - 0', 'Preußen Münster', 'msa', 'Uitverkocht', "Kownacki 15'", '', 'https://vm.tiktok.com/ZGd44WxoK/'],
  ['08/03/2025', 'Za', '14:00', 'Alemannia Aachen', '0 - 1', 'Dynamo Dresden', 'tiv', '30.700 fans', '', "Hauptmann 47'", 'https://vm.tiktok.com/ZGd443Bep/'],
  ['06/10/2024', 'Zo', '13:30', 'Fortuna Düsseldorf', '0 - 3', 'Hamburger SV', 'msa', 'Uitverkocht', '', "Dompé 8' · Glatzel 83' (pen.), 90'"],
  ['14/09/2024', 'Za', '15:30', 'Borussia Mönchengladbach', '1 - 3', 'VfB Stuttgart', 'bpk', '53.000 fans', "Pléa 27'", "Undav 21' · Demirović 57', 61'", ['https://vm.tiktok.com/ZGd44tdp1/', 'https://vm.tiktok.com/ZGd44bsLt/']],
  ['19/05/2024', 'Zo', '15:30', 'Fortuna Düsseldorf', '3 - 2', '1. FC Magdeburg', 'msa', '50.500 fans', "Tzolis 6', 20', 88'", "Teixeira 31' · Krempicki 47'", 'https://vm.tiktok.com/ZGd4gNmcG/'],
  ['25/02/2024', 'Zo', '17:30', 'Borussia Dortmund', '2 - 3', 'TSG Hoffenheim', 'sip', 'Uitverkocht', "Malen 21' · Schlotterbeck 25'", "Bebou 2' · Beier 61', 64'"],
  ['17/02/2024', 'Za', '20:30', 'Karlsruher SC', '2 - 2', 'Fortuna Düsseldorf', 'ksc', '26.500 fans', "Gondorf 48' · Herold 63'", "Tzolis 37', 51'", 'https://vm.tiktok.com/ZGd44wfru/'],
  ['17/02/2024', 'Za', '15:30', 'TSG Hoffenheim', '0 - 1', '1. FC Union Berlin', 'tsg', '19.050 fans', '', "Aaronson 84'"],
  ['25/11/2023', 'Za', '20:30', 'Fortuna Düsseldorf', '5 - 3', 'Schalke 04', 'msa', 'Uitverkocht', "Vermeij 12', 26' · Klaus 19' · Tzolis 65' · Niemiec 90+4'", "Kamiński 57' · Kalas 74' · Lasme 75'"],
  ['11/11/2023', 'Za', '14:00', 'MSV Duisburg', '1 - 2', 'FC Ingolstadt', 'msv', '8.800 fans', "Esswein 80' (pen.)", "Kopacz 56' · Fröde 70'"],
  ['19/02/2023', 'Zo', '17:30', 'Borussia Dortmund', '4 - 1', 'Hertha BSC', 'sip', 'Uitverkocht', "Adeyemi 27' · Malen 31' · Reus 76' · Brandt 90'", "Tousart 46'", ['https://vm.tiktok.com/ZGd4oJDae/']],
  ['29/01/2023', 'Zo', '15:30', 'Schalke 04', '0 - 0', '1. FC Köln', 'vel', 'Uitverkocht', '', '', ['https://vm.tiktok.com/ZGd44TMD3/', 'https://vm.tiktok.com/ZGd4oLeLH/']],
  ['28/01/2023', 'Za', '14:00', 'MSV Duisburg', '1 - 2', 'VfL Osnabrück', 'msv', '11.400 fans', "Stoppelkamp 50'", "Kleinhansl 18' · Tesche 36'"],
  ['27/01/2023', 'Vr', '18:30', 'Fortuna Düsseldorf', '3 - 2', '1. FC Magdeburg', 'msa', '29.433 fans', "Kownacki 9', 34' · Appelkamp 85'", "Kwarteng 6', 60'"],
  ['30/10/2022', 'Zo', '17:30', 'Schalke 04', '0 - 2', 'SC Freiburg', 'vel', 'Uitverkocht', '', "Grifo 45+1', 61' (pen.)"],
  ['11/09/2022', 'Zo', '13:00', 'MSV Duisburg', '0 - 1', 'Dynamo Dresden', 'msv', '13.500 fans', '', "Kutschke 72' (pen.)", 'https://vm.tiktok.com/ZGd4bGpBe/'],
  ['10/09/2022', 'Za', '20:30', 'Fortuna Düsseldorf', '3 - 1', 'FC Hansa Rostock', 'msa', '26.800 fans', "Kownacki 10' · Sobottka 27' · Iyoha 77'", "Fröde 61'", 'https://vm.tiktok.com/ZGd44xruv/'],
  ['20/11/2021', 'Za', '15:30', 'Borussia Dortmund', '2 - 1', 'VfB Stuttgart', 'sip', '57.900 fans · coronamaatregelen', "Malen 56' · Reus 85'", "Massimo 63'"],
  ['07/12/2019', 'Za', '15:30', 'Borussia Dortmund', '5 - 0', 'Fortuna Düsseldorf', 'sip', 'Uitverkocht', "Reus 42', 70' · Hazard 58' · Sancho 63', 74'", ''],
  ['24/02/2019', 'Zo', '18:00', 'Borussia Dortmund', '3 - 2', 'Bayer Leverkusen', 'sip', 'Uitverkocht', "Zagadou 30' · Sancho 38' · Götze 60'", "Volland 37' · Tah 75'"],
  ['09/02/2019', 'Za', '15:30', 'Borussia Dortmund', '3 - 3', 'TSG Hoffenheim', 'sip', 'Uitverkocht', "Sancho 32' · Götze 43' · Guerreiro 66'", "Belfodil 75', 87' · Kadeřábek 83'"],
  ['26/01/2019', 'Za', '15:30', 'Borussia Dortmund', '5 - 1', 'Hannover 96', 'sip', 'Uitverkocht', "Hakimi 24' · Reus 60' · Götze 62' · Guerreiro 67' · Witsel 90'", "Bakalorz 86'"],
  ['28/11/2018', 'Wo', '21:00', 'Borussia Dortmund', '0 - 0', 'Club Brugge', 'sip', 'Uitverkocht · Champions League', '', ''],
  ['10/11/2018', 'Za', '13:00', '1. FC Köln', '8 - 1', 'Dynamo Dresden', 'rhe', 'Uitverkocht', "Córdoba 3', 51' · Terodde 42', 46', 61' · Hector 56', 83' · Schaub 78'", "Atik 72'", 'https://vm.tiktok.com/ZGd44orBt/'],
  ['25/08/2018', 'Za', '15:30', 'Fortuna Düsseldorf', '1 - 2', 'FC Augsburg', 'msa', '40.000 fans', "Raman 39'", "Hinteregger 57' · Hahn 76'"],
  ['11/03/2018', 'Zo', '18:00', 'Borussia Dortmund', '3 - 2', 'Eintracht Frankfurt', 'sip', 'Uitverkocht', "Russ 12' (e.d.) · Batshuayi 77', 90+4'", "Jović 75' · Blum 90+1'"],
  ['03/02/2018', 'Za', '18:30', 'Borussia Mönchengladbach', '0 - 1', 'RB Leipzig', 'bpk', '49.000 fans', '', "Lookman 89'"],
  ['16/12/2017', 'Za', '18:30', 'Borussia Dortmund', '2 - 1', 'TSG Hoffenheim', 'sip', 'Uitverkocht', "Aubameyang 63' (pen.) · Pulisic 89'", "Uth 21'"],
  ['21/04/2017', 'Vr', '18:30', 'Fortuna Düsseldorf', '1 - 3', 'FC St. Pauli', 'msa', '28.429 fans', "Hoffmann 72'", "Ziereis 78' · Buchtmann 83' · Bouhaddouz 90+3'"],
  ['05/11/2015', 'Do', '19:00', 'Borussia Dortmund', '4 - 0', 'FK Qäbälä', 'sip', '57.000 fans · Europa League', "Reus 28' · Aubameyang 45' · Zenjov 67' (e.d.) · Mkhitaryan 70'", '']
];
// Afstand met de auto, heen en terug vanaf Antwerpen-centrum (OSRM, afgerond op 10 km)
const KM = { tiv: 290, rhe: 410, vel: 440, ksc: 980, msa: 400, sip: 470, bpk: 350, mew: 750, tsg: 950, boc: 440, msv: 370, fws: 800, lps: 700 };

// Opmerking bij een specifieke wedstrijd (key = 'dd/mm/jjjj|stadion')
const MNOTE = {
  '06/10/2024|msa': { club: 'Hamburger SV', nl: 'De HSV-ultras waren er niet bij. Hun trein werd tegengehouden en ze keerden terug naar huis.', en: 'The HSV ultras weren’t there. Their train was stopped and they went back home.', de: 'Die HSV-Ultras waren nicht dabei. Ihr Zug wurde gestoppt und sie sind wieder nach Hause gefahren.' }
};
