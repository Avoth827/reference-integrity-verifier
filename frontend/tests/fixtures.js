// Canned backend responses shared by the unit tests, e2e tests and mock server.
// Shape follows the contract in frontend/README.md.

export const RESULT_CORRECT = {
  key: 'vaswani2017attention',
  status: 'correct',
  title: 'Attention Is All You Need',
  author: 'Vaswani, Ashish et al.',
  year: '2017',
  doi: '10.48550/arXiv.1706.03762',
  url: '',
  missing_fields: [],
  suggested_bibtex: '@inproceedings{vaswani2017attention, title={Attention Is All You Need}}',
  raw_bibtex: '@inproceedings{vaswani2017attention, title={Attention Is All You Need}}',
};

export const RESULT_URL_ONLY = {
  key: 'goodfellow2016deep',
  status: 'correct',
  title: 'Deep Learning',
  author: 'Goodfellow, Ian et al.',
  year: '2016',
  doi: '',
  url: 'http://www.deeplearningbook.org',
  missing_fields: [],
  suggested_bibtex: '',
  raw_bibtex: '@book{goodfellow2016deep, title={Deep Learning}}',
};

export const RESULT_MISSING = {
  key: 'he2016resnet',
  status: 'missing_info',
  title: 'Deep Residual Learning for Image Recognition',
  author: 'He, Kaiming et al.',
  year: '2016',
  doi: '10.1109/CVPR.2016.90',
  url: '',
  missing_fields: ['journal', 'volume', 'pages'],
  suggested_bibtex: '@inproceedings{he2016resnet, pages={770--778}}',
  raw_bibtex: '@article{he2016resnet, title={Deep Residual Learning}}',
};

export const RESULT_POSSIBLE = {
  key: 'shannon1948mathematical',
  status: 'possible_match',
  title: 'A Mathematical Theory of Communication',
  author: 'Shannon, Claude E.',
  year: '1948',
  doi: '',
  url: '',
  missing_fields: [],
  suggested_bibtex: '',
  raw_bibtex: '@article{shannon1948mathematical, year={1952}}',
};

// Backend returns nothing but the key + raw text when it cannot find the work.
export const RESULT_NOT_FOUND = {
  key: 'ghost2025hallucinated',
  status: 'not_found',
  title: '',
  author: '',
  year: '',
  doi: '',
  url: '',
  missing_fields: [],
  suggested_bibtex: '',
  raw_bibtex: '',
};

export const ALL_RESULTS = [
  RESULT_CORRECT,
  RESULT_URL_ONLY,
  RESULT_MISSING,
  RESULT_POSSIBLE,
  RESULT_NOT_FOUND,
];

export const ok = (results) => ({ results });
