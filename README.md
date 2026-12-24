<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/topology-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/topology-light.svg">
  <img alt="Network topology and trust boundary banner" src="./assets/topology-dark.svg" width="100%">
</picture>

# HJunsField
**Engineering the invisible** — 인프라 · 클라우드 · 정보보안 엔지니어링 학습 및 도구 구축 기록

---

## About

네트워크 토폴로지, 시스템 운영, 클라우드 인프라 및 보안 관점을 중심으로 직접 환경을 구성하고 도구를 만들며 검증 과정을 기록하고 있습니다.  
**관심 직무:** 인프라 엔지니어 · 클라우드 엔지니어 · 정보보안 엔지니어

> 사실 기반의 기록을 원칙으로 합니다. 완료된 구현·실습과 개발 미리보기 또는 구축 예정 항목을 구분해 표기합니다.

---

## Projects

### ITOC — 사내 IT 서비스 데스크 로컬 실행판
- **저장소:** [HJunsField/itoc](https://github.com/HJunsField/itoc)
- **구성:** Python · FastAPI · SQLite · JavaScript
- **목적 및 기능:** 요청 접수, 담당자 배정, 1:1 대화, 협업, 실적 및 Excel 보고서 기능을 로컬 환경에서 다루기 위한 사내 IT 서비스 데스크 실행판입니다.
- **검증 및 공개 자료:** 실제 PC·모바일 화면과 가상 데이터 검증 기록을 저장소에 공개했습니다.

### TAC Workbench — SSH / SFTP / Serial 통합 데스크톱 작업 공간
- **저장소:** [HJunsField/TAC](https://github.com/HJunsField/TAC)
- **구성:** Tauri · Rust · React · TypeScript · xterm.js
- **목적 및 기능:** 다중 탭, 분할 작업 공간, 연결 설정, 파일 탐색 UI를 통해 SSH·SFTP·Serial 작업을 단일 데스크톱 작업 공간에서 다루기 위한 도구입니다.
- **상태 및 검증:** **개발 미리보기 상태**입니다. 일부 기능과 OS별 실제 환경 검증은 진행 중이며 정식 릴리스가 아닙니다.

### UNSEEN — 인프라 포트폴리오 정적 사이트
- **저장소:** [HJunsField/Portfolio-Site](https://github.com/HJunsField/Portfolio-Site) · **사이트:** [hjunsfield.github.io/Portfolio-Site](https://hjunsfield.github.io/Portfolio-Site/)
- **목적 및 기능:** 네트워크·Windows·Linux·AWS 인프라 사례를 정리한 반응형 정적 포트폴리오입니다.
- **검증 및 공개 자료:** 실습 완료와 구축 예정 상태를 분리해 표현하고, PC·모바일 렌더링 자료를 공개했습니다.

---

## Technical Stack

| 구분 | 실습 · 구축 · 검증 기록 | 개발 · 도구 구현 |
| :--- | :--- | :--- |
| **인프라 & 시스템** | Linux, Windows Server | Tauri, Rust |
| **네트워크 & 보안** | 네트워크 토폴로지·보안 관점 학습 및 실습 | SSH, SFTP, Serial 워크플로 UI |
| **클라우드** | AWS 인프라 사례 정리 및 구축 범위 검증 | 정적 웹 배포 |
| **개발 & 웹** | — | Python, FastAPI, SQLite, JavaScript, TypeScript, React, xterm.js |

---

## Links

- **GitHub:** [github.com/HJunsField](https://github.com/HJunsField)
- **UNSEEN Portfolio:** [hjunsfield.github.io/Portfolio-Site](https://hjunsfield.github.io/Portfolio-Site/)
