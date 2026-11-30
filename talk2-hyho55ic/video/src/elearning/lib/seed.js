// Progress seeds so the lessons look mid-course (same shapes the app saves itself).
const chips = open => ['きのう したこと', '進捗', 'きょう すること', '問題・確認', 'お願い'].map(label => ({ label, open }));
const day = (day, probes) => ({ day, kind: 'asa', cards: 5, cardTotal: 5, units: 5, unitTotal: 5, komariOpen: true,
  komariBoxes: 2, komariTotal: 2, probes, chips: chips(true) });
const ASAKAI = { meetingId: 'asakai_kantan', done: [day('月曜日', 0), day('火曜日', 1), day('水曜日', 0)], drafts: {}, weekPending: false };
async function seedAsakai(page, base) {
  await page.goto(base + '/map'); await page.waitForLoadState('domcontentloaded');
  await page.evaluate(v => localStorage.setItem('nexmax:v1:asakai-resume:asakai_kantan', JSON.stringify(v)), ASAKAI);
}
module.exports = { seedAsakai };
