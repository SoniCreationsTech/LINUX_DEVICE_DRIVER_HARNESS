# Publish to GitHub
The current repository is SoniCreationsTech/LINUX_DEVICE_DRIVER_HARNESS (public). A separate private repository requires explicit owner authorization. If pushing from an extracted archive with no Git history, create the repository without an initial README. Review staged content and license decisions first. Authenticate locally with `gh auth login`; verify with `gh auth status`. Never share tokens.

```sh
git init -b main
git add .
git diff --cached --stat
git diff --cached
git commit -m "feat: initialize KernelForge starter"
git remote add origin https://github.com/SoniCreationsTech/LINUX_DEVICE_DRIVER_HARNESS.git
git push -u origin main
git ls-remote origin refs/heads/main
```
If the remote has history, clone it and use a feature branch instead. Do not overwrite or force push. Verify CI from the Actions tab.
