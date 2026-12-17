# Contributing

Thank you for your interest in contributing!

## Issue First Policy

**Please open an Issue before submitting a Pull Request.**
This helps us discuss the approach before you invest time writing code.
Feature requests may or may not be accepted — the maintainer will decide on a case-by-case basis.

Exception: trivial fixes such as typos do not require an issue.

For vulnerabilities, follow [SECURITY.md](SECURITY.md) instead of opening a public issue.

## Development Setup

Use a POSIX system, prek, and a Python environment with Hermes Agent installed.

```bash
git clone https://github.com/Tiryoh/hermes-session-files.git
cd hermes-session-files
prek install
```

### Before Submitting a PR

Run these checks from the repository root in a dedicated development environment. The last command can install declared dependencies. No build step is required.

```bash
git diff --check HEAD
python3 check.py
hermes plugins doctor --ci .
hermes plugins validate . --install-deps
```

`doctor` checks plugin loading and registration. `validate` also checks the manifest against registered hooks for [catalog admission](https://hermesagent.com/docs/developer-guide/plugins/catalog-submission). Report any failures already present on the base branch separately.

Use the [PR template](.github/pull_request_template.md) to record commands, results, and any AI assistance. Redact private paths and session data. For AI-assisted commits, follow the [commit provenance rules](AGENTS.md#commit-provenance).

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

脆弱性は公開 Issue に投稿せず、[SECURITY.md](SECURITY.md) の手順で報告してください。

## 開発環境のセットアップ

POSIX 環境で、prek と Hermes Agent をインストールした Python 環境を用意してください。

```bash
git clone https://github.com/Tiryoh/hermes-session-files.git
cd hermes-session-files
prek install
```

### PR を出す前に

開発専用の環境で、リポジトリのルートから以下を実行してください。最後のコマンドは宣言された依存パッケージをインストールする場合があります。ビルドは不要です。

```bash
git diff --check HEAD
python3 check.py
hermes plugins doctor --ci .
hermes plugins validate . --install-deps
```

`doctor` はプラグインの読み込みと登録を確認します。`validate` は[カタログ掲載要件](https://hermesagent.com/docs/developer-guide/plugins/catalog-submission)に沿って、マニフェストの宣言と実際に登録されるフックの一致も確認します。変更前から失敗している項目は、新たな失敗と区別して報告してください。

[PR テンプレート](.github/pull_request_template.md) に実行コマンド、結果、AI の利用状況を記載してください。個人のパスやセッション情報は伏せてください。AI を利用したコミットには [出所の記載ルール](AGENTS.md#commit-provenance) が適用されます。

## プルリクエストのガイドライン

- PR の説明に関連する Issue を記載してください (例: `Closes #123`)。
- 変更は1つの Issue につき1つの PR にまとめてください。
- プルリクエストを提出した時点で、その貢献が [MIT ライセンス](LICENSE) のもとで公開されることに同意したものとみなします。

## クレジット

貢献の度合いに応じて、メンテナの判断により README にコントリビューターとしてお名前を掲載することがあります。