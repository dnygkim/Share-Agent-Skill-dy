// E 디자인 — 작업 화면(Astryx)의 프로젝트 테마. design_track.py astryx setup 이 깔고, astryx export 가 theme.css 로 빌드한다.
// 색 · 서체 · 모서리는 프로젝트 토큰(assets/tokens.css · DESIGN.md)과 같은 값으로 맞춘다 — 여기서 새로 정하지 않는다.
// 필드 전체: astryx docs author-a-theme · 토큰 이름: astryx docs tokens · 컴포넌트별 덮어쓰기 대상: astryx theme targets
import {defineTheme} from '@astryxdesign/core/theme';
import {themePalette} from '@astryxdesign/core/palette';

const ACCENT = '#3b5bdb'; // 주 동작 색 — tokens.css 의 강조색
const NEUTRAL = '#6b6b70'; // 무채색 계열의 씨앗 — tokens.css 의 글자색 계열
const KO = 'Pretendard, -apple-system, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif';

export const projectTheme = defineTheme({
  name: 'project',
  palette: themePalette({accent: ACCENT, neutral: NEUTRAL, recipe: 'astryx-oklch-v2'}),
  typography: {
    body: {family: 'Pretendard Variable', fallbacks: KO},
    heading: {family: 'Pretendard Variable', fallbacks: KO},
  },
  radius: {base: 6, multiplier: 1},
  // 밝은 화면 · 어두운 화면에서 강조색을 같은 값으로 고정하려면 아래 줄을 살린다.
  // tokens: {'--color-accent': [ACCENT, ACCENT], '--color-on-accent': ['#ffffff', '#ffffff']},
});
