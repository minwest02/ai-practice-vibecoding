// 5주차: 키워드 기반 자동 카테고리 분류
// 할 일 텍스트에서 키워드를 찾아 업무/개인/공부 중 가장 잘 맞는 카테고리를 추천한다.

const CLASSIFIER_KEY = 'todoApp.classifier';

const DEFAULT_KEYWORDS = {
  work: ['회의', '보고서', '회사', '업무', '출근', '퇴근', '메일', '미팅', '프로젝트', '기획', '발표',
    '고객', '거래처', '결재', '스케줄', '마감', '야근', '출장', '팀장', '제안서', '계약', '견적'],
  personal: ['영화', '운동', '헬스', '산책', '쇼핑', '장보기', '청소', '빨래', '요리', '약속', '친구',
    '가족', '여행', '병원', '생일', '데이트', '게임', '카페', '은행', '택배', '이사', '저녁'],
  study: ['공부', '과제', '시험', '강의', '수업', '복습', '예습', '독서', '책', '영어', '토익', '코딩',
    '프로그래밍', '자격증', '논문', '레포트', '학습', '문제집', '단어', '바이브 코딩', '중간고사', '기말고사'],
};

// "4장", "3챕터"처럼 숫자+장/챕터는 공부로 본다
const STUDY_PATTERN = /\d+\s*(장|챕터|단원|강)(?![가-힣])/;

function loadClassifierSettings() {
  const fallback = { enabled: true, keywords: structuredClone(DEFAULT_KEYWORDS) };
  try {
    const saved = JSON.parse(localStorage.getItem(CLASSIFIER_KEY));
    if (!saved || !saved.keywords) return fallback;
    return { enabled: saved.enabled !== false, keywords: { ...fallback.keywords, ...saved.keywords } };
  } catch (e) {
    return fallback;
  }
}

function saveClassifierSettings(settings) {
  try { localStorage.setItem(CLASSIFIER_KEY, JSON.stringify(settings)); } catch (e) { /* 무시 */ }
}

/**
 * 텍스트를 분석해 추천 카테고리를 돌려준다.
 * @returns {{category: string, matched: string[]} | null} 키워드가 없거나 동점이면 null
 */
function suggestCategory(text, keywords) {
  const lower = text.toLowerCase();
  const scores = Object.entries(keywords).map(([category, words]) => {
    const matched = words.filter((w) => w && lower.includes(w.toLowerCase()));
    if (category === 'study' && STUDY_PATTERN.test(text)) matched.push('N장');
    return { category, matched };
  });
  scores.sort((a, b) => b.matched.length - a.matched.length);
  const [best, second] = scores;
  if (best.matched.length === 0 || best.matched.length === second.matched.length) return null;
  return best;
}
