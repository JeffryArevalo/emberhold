"""What is said in Emberhold: name: (text, sounds in the phonetic alphabet of the voice model, speed)"""
TALE = {
    'in0': ('The winter came a hundred years ago, and it never left.', 'ðə wˈɪntə kˈAm ə hˈʌndɹəd jˈɪəz əɡˈQ, ənd ɪt nˈɛvə lˈɛft.', .84),
    'in1': ('Six of you made it over the pass.', 'sˈɪks əv juː mˈAd ɪt ˌQvə ðə pˈɑːs.', .86),
    'in2': ('In the middle of the valley stands the Great Furnace, cold for a hundred years.', 'ɪn ðə mˈɪdᵊl əv ðə vˈali stˈandz ðə ɡɹˈAt fˈɜːnɪs, kˈQld fɔːɹ ə hˈʌndɹəd jˈɪəz.', .86),
    'in3': ('Firewood still lies on its steps, as if someone had been waiting.', 'fˈIəwʊd stˈɪl lˈIz ɒn ɪts stˈɛps, az ɪf sˈʌmwʌn had biːn wˈAtɪŋ.', .84),
    'lit': ('The Great Furnace is burning again.', 'ðə ɡɹˈAt fˈɜːnɪs ɪz bˈɜːnɪŋ əɡˈɛn.', .86),
    'ch1': ('The smoke of the Furnace stands high above the valley. It can be seen for miles. If anyone is still out there, they know now.', 'ðə smˈQk əv ðə fˈɜːnɪs stˈandz hˈI əbˈʌv ðə vˈali. ɪt kan biː sˈiːn fɔː mˈIlz. ɪf ˈɛniwʌn ɪz stˈɪl ˈWt ðɛː, ðA nˈQ nˈW.', .88),
    'ch2': ('Ash has been restless since morning. Beyond the cliffs a white wall is growing, higher than any mountain. The first blizzard is on its way.', 'ˈaʃ haz biːn ɹˈɛstləs sɪns mˈɔːnɪŋ. bɪjˈɒnd ðə klˈɪfs ə wˈIt wˈɔːl ɪz ɡɹˈQɪŋ, hˈIə ðan ˌɛni mˈWntɪn. ðə fˈɜːst blˈɪzəd ɪz ɒn ɪts wˈA.', .88),
    'ch3': ('After the storm there are footprints in the snow. They lead away from the settlement, and they are not ours. It is time to find out what is left of the world.', 'ˈɑːftə ðə stˈɔːm ðɛːɹ ɑː fˈʊtpɹɪnts ɪn ðə snˈQ. ðA lˈiːd əwˈA fɹɒm ðə sˈɛtᵊlmənt, ənd ðA ɑː nˌɒt ˈWəz. ɪt ɪz tˈIm tə fˈInd ˈWt wɒt ɪz lˈɛft əv ðə wˈɜːld.', .88),
    'ch4': ('In the old journal the scouts brought back, one line is underlined twice: When the Great Frost comes, wood will not save you. Iron and good company will.', 'ɪn ðɪ ˈQld ʤˈɜːnᵊl ðə skˈWts bɹˈɔːt bˈak, wˈʌn lˈIn ɪz ˌʌndəlˈInd twˈIs: wɛn ðə ɡɹˈAt fɹˈɒst kˈʌmz, wˈʊd wɪl nˌɒt sˈAv juː. ˈIən ənd ɡˈʊd kˈʌmpəni wˈɪl.', .88),
    'ch5': ('The sun hardly climbs over the cliffs any more. The animals are leaving the forest, all in the same direction. The old Keepers called this time the Long Dark. After it comes the Great Frost.', 'ðə sˈʌn hˈɑːdli klˈImz ˌQvə ðə klˈɪfs ˌɛni mˈɔː. ðɪ ˈanɪmᵊlz ɑː lˈiːvɪŋ ðə fˈɒɹɪst, ˈɔːl ɪn ðə sˈAm dəɹˈɛkʃᵊn. ðɪ ˈQld kˈiːpəz kˈɔːld ðɪs tˈIm ðə lˈɒŋ dˈɑːk. ˈɑːftəɹ ɪt kˈʌmz ðə ɡɹˈAt fɹˈɒst.', .88),
    'ch6': ('The wind has stopped. That is the worst of it: the silence. Then the first window cracks. Close the doors, Keeper. Keep the fire alive.', 'ðə wˈɪnd haz stˈɒpt. ðˈat ɪz ðə wˈɜːst əv ɪt: ðə sˈIləns. ðˈɛn ðə fˈɜːst wˈɪndQ kɹˈaks. klˈQz ðə dˈɔːz, kˈiːpə. kˈiːp ðə fˈIəɹ əlˈIv.', .84),
    'ch7': ('It is over. The sky is so clear that you can see every star. Now everybody who is still out there should know that this valley is alive.', 'ɪt ɪz ˈQvə. ðə skˈI ɪz sˌQ klˈɪə ðat juː kan sˈiː ˈɛvɹi stˈɑː. nˈW ˈɛvɹibɒdi hˌuː ɪz stˈɪl ˈWt ðɛː ʃʊd nˈQ ðat ðɪs vˈali ɪz əlˈIv.', .88),
    'warn': ('Ash is howling. A blizzard is coming.', 'ˈaʃ ɪz hˈWlɪŋ. ə blˈɪzəd ɪz kˈʌmɪŋ.', .86),
    'frost': ('The Great Frost. Keep the fire alive. Whatever it takes.', 'ðə ɡɹˈAt fɹˈɒst. kˈiːp ðə fˈIəɹ əlˈIv. wɒtˈɛvəɹ ɪt tˈAks.', .82),
    'thaw': ('The Great Frost is over. Open the doors.', 'ðə ɡɹˈAt fɹˈɒst ɪz ˈQvə. ˈQpᵊn ðə dˈɔːz.', .86),
    'wait': ('Its light climbs over the cliffs. But nobody answers. Not yet.', 'ɪts lˈIt klˈImz ˌQvə ðə klˈɪfs. bˌʌt nˈQbədi ˈɑːnsəz. nˌɒt jˈɛt.', .82),
    'end0': ('And then there is light.', 'ənd ðˈɛn ðɛːɹ ɪz lˈIt.', .80),
    'end1': ('It climbs over the cliffs, higher than any storm.', 'ɪt klˈImz ˌQvə ðə klˈɪfs, hˈIə ðan ˌɛni stˈɔːm.', .84),
    'end2': ('Far away, behind the mountains, another light answers.', 'fˈɑːɹ əwˈA, bɪhˈInd ðə mˈWntɪnz, ənˈʌðə lˈIt ˈɑːnsəz.', .84),
    'end3': ('And another. And another.', 'ənd ənˈʌðə. ənd ənˈʌðə.', .80),
    'end4': ('You are not the only ones.', 'juː ɑː nˌɒt ðɪ ˈQnli wˈʌnz.', .80),
    'over': ('But a fire that has burned once can burn again.', 'bʌt ə fˈIə ðat haz bˈɜːnd wˈʌns kan bˈɜːn əɡˈɛn.', .84),
}
# short words of the people: kind of voice -> (voice, pitch) ; every kind says all of CHAT
FOLK = {'m': [('am_michael', 1.0), ('am_fenrir', .94)], 'f': [('af_heart', 1.0), ('af_bella', .97)], 'k': [('af_heart', 1.30)]}
CHAT = [('Hello!', 'həlˈO!', .95), ('Yes?', 'jˈɛs?', .85), ('Keeper!', 'kˈipəɹ!', .9), ('Stay warm!', 'stˌA wˈɔɹm!', .95), ('So cold.', 'sˌO kˈOld.', .85)]
