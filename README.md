[README.md](https://github.com/user-attachments/files/26586313/README.md)
# Smart Download Organizer

다운로드 폴더에 누적되는 파일을 **확장자**와 **수정 날짜(연-월)** 기준으로 정리해 주는 Windows 유틸리티입니다.  
실행 전에 미리보기를 제공하여 어떤 파일이 어느 폴더로 이동되는지 확인할 수 있고, 정리 후에는 작업 결과를 JSON 로그로 저장합니다.

## 1. 실행 환경
- 운영체제: Windows 10 / Windows 11
- 실행 방식:
  - `SmartDownloadOrganizer.exe` 직접 실행
  - 또는 Python으로 소스 실행
- Python 버전: Python 3.10 이상 권장
- 관리자 권한: 일반적으로 필요 없음
- 인터넷 연결: EXE 빌드 시 최초 패키지 설치 과정에서만 필요할 수 있음

## 2. 주요 기능
- 대상 폴더 선택 기능 (기본값: Downloads)
- 정리 방식 선택
  - 파일 유형별 정리
  - 연-월별 정리
  - 파일 유형 / 연-월별 정리
- 정리 전 미리보기 제공
- 중복 파일 처리 방식 선택
  - rename: 이름을 바꿔 둘 다 보관
  - skip: 기존 파일 유지, 새 파일 건너뜀
  - replace: 기존 파일 덮어쓰기
- 하위 폴더 포함 여부 선택
- 큰 파일 건너뛰기 옵션
- 정리 결과 JSON 로그 자동 저장

## 3. 실행 방법

### 3-1. EXE 파일로 실행
1. Release 또는 배포 폴더의 `SmartDownloadOrganizer.exe`를 실행합니다.
2. 대상 폴더를 선택합니다.
3. 정리 방식을 선택합니다.
4. 필요 시 옵션을 설정합니다.
5. `Preview` 버튼을 눌러 이동 예정 파일을 확인합니다.
6. `Organize` 버튼을 눌러 실제 정리를 수행합니다.

### 3-2. Python으로 실행
프로젝트 폴더에서 아래 명령어를 실행합니다.

```bash
py -m pip install -r requirements.txt
py srcpp.py
```

## 4. 설치 절차 (소스 기준)
1. 저장소를 내려받거나 ZIP을 압축 해제합니다.
2. 프로젝트 폴더에서 터미널을 엽니다.
3. 아래 명령어로 필요한 패키지를 설치합니다.

```bash
py -m pip install -r requirements.txt
```

4. 아래 명령어로 프로그램을 실행합니다.

```bash
py srcpp.py
```

## 5. EXE 빌드 방법
Windows 환경에서 프로젝트 폴더를 연 뒤 `build.bat`를 실행합니다.

빌드가 완료되면 아래 경로에서 실행 파일을 확인할 수 있습니다.

```text
dist\SmartDownloadOrganizer\SmartDownloadOrganizer.exe
```

## 6. 사용 방법
1. 프로그램 실행
2. 대상 폴더 선택
3. 정리 기준 선택
4. 필요한 옵션 설정
5. `Preview` 클릭
6. 결과 목록 확인
7. `Organize` 클릭
8. 정리 완료 후 로그 파일 확인

## 7. 저장 및 로그 구조
정리 작업을 수행하면 대상 폴더 아래에 `logs` 폴더가 생성되며, JSON 형식의 작업 로그가 저장됩니다.

```text
[대상 폴더]\logs```

로그에는 다음 정보가 포함됩니다.
- 실행 시각
- 정리 방식
- 이동된 파일 목록
- 건너뛴 파일 목록
- 오류 목록

## 8. 프로젝트 폴더 구조
GitHub 저장소는 아래 구조로 정리하는 것을 권장합니다.

```text
smart-download-organizer/
├─ src/
│  └─ app.py
├─ dist/
│  └─ SmartDownloadOrganizer/
│     ├─ SmartDownloadOrganizer.exe
│     └─ _internal/
├─ build.bat
├─ requirements.txt
├─ README.md
└─ .gitignore
```

## 9. GitHub / Release 업로드 권장 구성

### GitHub Repository
```text
smart-download-organizer/
├─ src/
│  └─ app.py
├─ build.bat
├─ requirements.txt
├─ README.md
└─ .gitignore
```

### GitHub Release
```text
SmartDownloadOrganizer_v1.0.0.zip
└─ SmartDownloadOrganizer/
   ├─ SmartDownloadOrganizer.exe
   └─ _internal/
```

추가로 소스 보관용 ZIP을 함께 올리려면 아래 파일도 함께 첨부할 수 있습니다.

```text
smart-download-organizer_source.zip
```

## 10. 관리자 권한 필요 여부
일반적인 사용자 폴더(예: Downloads, Documents, Desktop)에서는 관리자 권한이 필요하지 않습니다.  
단, 시스템 보호 폴더를 대상으로 정리하거나 권한 제한이 있는 경로를 사용할 경우 관리자 권한이 필요할 수 있습니다.
