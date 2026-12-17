# Contributing

Thank you for your interest in contributing!

## Issue First Policy

**Please open an Issue before submitting a Pull Request.**
This helps us discuss the approach before you invest time writing code.
Feature requests may or may not be accepted — the maintainer will decide on a case-by-case basis.

Exception: trivial fixes such as typos do not require an issue.

## Development Setup

Use a POSIX system, prek, and a Python environment with Hermes Agent installed.

```bash
git clone https://github.com/Tiryoh/hermes-session-files.git
cd hermes-session-files
prek install
python3 check.py
hermes plugins doctor --ci .
```

### Before Submitting a PR

1. Make sure lint passes with zero warnings.
2. Make sure tests pass.
3. Make sure the build succeeds.

## Pull Request Guidelines

- Reference the related Issue in your PR description (e.g., `Closes #123`).
- Keep changes focused — one PR per issue.
- By submitting a Pull Request, you agree that your contribution will be licensed under the [MIT License](LICENSE).

## Recognition

Contributors may be credited in the README at the maintainer's discretion.

---

# コントリビューションガイド

コントリビューションに興味を持っていただきありがとうございます!

## Issue First ポリシー

**プルリクエストを作成する前に、まず Issue を作成してください。**
コードを書く前に方針を相談することで、スムーズにコミュニケーションを進められます。
機能追加リクエストについては、受け入れるかどうかはメンテナが判断します。

例外: タイポの修正などの軽微な修正は Issue 不要です。

## 開発環境のセットアップ

POSIX 環境で、prek と Hermes Agent をインストールした Python 環境を用意してください。

```bash
git clone https://github.com/Tiryoh/hermes-session-files.git
cd hermes-session-files
prek install
python3 check.py
hermes plugins doctor --ci .
```

### PR を出す前に

1. Lint が警告ゼロで通ること。
2. テストが通ること。
3. ビルドが成功すること。

## プルリクエストのガイドライン

- PR の説明に関連する Issue を記載してください (例: `Closes #123`)。
- 変更は1つの Issue につき1つの PR にまとめてください。
- プルリクエストを提出した時点で、その貢献が [MIT ライセンス](LICENSE) のもとで公開されることに同意したものとみなします。

## クレジット

貢献の度合いに応じて、メンテナの判断により README にコントリビューターとしてお名前を掲載することがあります。
