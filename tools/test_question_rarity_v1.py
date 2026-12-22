"""Question rarity: per-source percentile tiers, trap and low-signal rules, post-answer chip."""
import json, subprocess
from pathlib import Path
from app_page import app_source
ROOT = Path(__file__).resolve().parents[1]
core = (ROOT / 'app/src/main/modules/question_rarity.js').read_text()
script = core + r'''
const r=(o)=>nkQuestionRarity(o);
const cases={
  legendary:r({source:'UWorld',percent:37,correct:'A',selection:{A:37,B:30,C:20,D:13}}),
  great:r({source:'UWorld',percent:38,correct:'A',selection:{A:38,B:20,C:22,D:20}}),
  rare:r({source:'UWorld',percent:61,correct:'A',selection:{A:61,B:13,C:13,D:13}}),
  easy:r({source:'UWorld',percent:62,correct:'A',selection:{A:62,B:30,C:4,D:4}}),
  trap:r({source:'UWorld',percent:40,correct:'C',selection:{A:5,B:45,C:40,D:10}}),
  review:r({source:'UWorld',percent:24,correct:'A',selection:{A:24,B:26,C:25,D:25},optionCount:4}),
  chanceTrap:r({source:'UWorld',percent:17,correct:'A',selection:{A:17,B:54,C:10,D:10,E:9},optionCount:5}),
  marrow:r({source:'Marrow',percent:25,correct:'A',selection:{A:25,B:60,C:10,D:5}}),
  marrowGreat:r({source:'Marrow',percent:30,correct:'A',selection:{A:30,B:40,C:20,D:10}}),
  missing:r({source:'UWorld',percent:null})
};
console.log(JSON.stringify(cases));
'''
out = json.loads(subprocess.run(['node', '-e', script], capture_output=True, text=True, check=True).stdout)
assert out['legendary']['tier'] == 'legendary' and out['great']['tier'] == 'great'
assert out['rare']['tier'] == 'rare' and out['easy']['tier'] == 'easy' and not out['easy']['trap']
assert out['trap']['tier'] == 'great' and out['trap']['trap'] is True
assert out['review']['tier'] == 'review' and out['review']['label'] == 'Low signal'
assert out['chanceTrap']['tier'] == 'legendary' and out['chanceTrap']['trap'] is True
assert out['marrow']['tier'] == 'legendary' and out['marrowGreat']['tier'] == 'great'
assert out['legendary']['stars'] == 5 and out['legendary']['difficulty'] == 'Very Hard'
assert out['great']['stars'] == 4 and out['great']['difficulty'] == 'Hard'
assert out['rare']['stars'] == 3 and out['rare']['difficulty'] == 'Moderate'
assert out['easy']['stars'] == 2 and out['easy']['difficulty'] == 'Easy'
assert out['review']['stars'] == 0 and out['review']['difficulty'] == 'Unrated'
assert out['marrow']['stars'] == 5 and out['marrowGreat']['stars'] == 4
extra_js = core + r'''
console.log(JSON.stringify({
  uwVeryEasy: nkQuestionRarity({source:'UWorld',percent:78,correct:'A',selection:{A:78,B:10,C:7,D:5}}),
  marrowVeryEasy: nkQuestionRarity({source:'Marrow',percent:72,correct:'A',selection:{A:72,B:10,C:10,D:8}}),
  marrowEasy: nkQuestionRarity({source:'Marrow',percent:71,correct:'A',selection:{A:71,B:10,C:10,D:9}}),
  markup3: nkDifficultyStarsMarkup(3),
  markup0: nkDifficultyStarsMarkup(0),
}));
'''
extra = json.loads(subprocess.run(['node', '-e', extra_js], capture_output=True, text=True, check=True).stdout)
assert extra['uwVeryEasy']['stars'] == 1 and extra['uwVeryEasy']['difficulty'] == 'Very Easy'
assert extra['marrowVeryEasy']['stars'] == 1 and extra['marrowEasy']['stars'] == 2
assert extra['markup3'].count('is-on') == 3 and extra['markup3'].count('is-off') == 2
assert extra['markup0'].count('is-on') == 0 and extra['markup0'].count('is-off') == 5
assert out['missing'] is None
page = app_source()
assert page.count('function nkQuestionRarity(') == 1
assert page.index('function nkQuestionRarity(') < page.index('function nkUworldStatistics(')
assert 'data-nk-tier="${rarity.tier}"' in page
assert 'data-nk-stars="${rarity.stars}"' in page and 'data-nk-diff="${esc(rarity.difficulty)}"' in page
feel = (ROOT / 'app/src/main/assets/redesign/nk-feel.js').read_text()
assert "c.getAttribute('data-nk-tier')" in feel and 'nkr-tier' in feel
assert "c.getAttribute('data-nk-stars')" in feel and 'nkr-stars' in feel and 'nkr-diff-label' in feel
assert '@media (prefers-reduced-motion: reduce)' in page and '.is-legendary' in page
print('QUESTION_RARITY_OK tiers/stars/trap/low-signal/per-source/post-answer')
# Only a correct answer earns foil and motion; a miss shows the tier quietly.
css = (ROOT / 'app/src/main/assets/app.css').read_text()
assert ':has(> .nk-answer-outcome.is-correct) > .nk-uworld-cohort.nk-uworld-cohort:is(.is-rare,.is-great,.is-legendary) :is(b,.nkr-tier)' in css
assert 'animation: nkr-glint' not in css.split(':has(> .nk-answer-outcome.is-correct)')[0].split('/* Rarity tiers')[-1]
# Records that lost the overall % fall back to the correct option's pick-rate.
uw = (ROOT / 'app/src/main/modules/uworld_biochemistry.js').read_text()
assert 'if(value==null&&correct&&selection&&selection[correct]!=null)value=selection[correct];' in uw
print('QUESTION_RARITY_EARNED_OK')
