# Security Guide

## Important Security Practices

### Environment Variables

**NEVER commit API keys or secrets to version control.**

All sensitive credentials should be stored in environment variables:

1. Copy `env.example` to `.env` in the root directory
2. Fill in your actual API keys
3. Make sure `.env` is in `.gitignore` (already configured)

### Required Environment Variables

- `GROQ_API_KEY` - Groq API key for LLM functionality
- `BROWSERBASE_API_KEY` - Browserbase API key for browser automation
- `LAVA_SECRET_KEY` - Lava secret key
- `LAVA_CONNECTION_SECRET` - Lava connection secret
- `LAVA_PRODUCT_SECRET` - Lava product secret

### Frontend Environment Variables

For Next.js frontend, create a `.env.local` file in `frontend/my-app/` with the same variables.

### Before Committing

Before pushing to GitHub, ensure:

1. ✅ No API keys are hardcoded in any files
2. ✅ `.env` file is not tracked (check with `git status`)
3. ✅ `keys.txt` or similar secret files are deleted
4. ✅ All references to real API keys are removed from code

### If You Accidentally Commit Secrets

If you accidentally commit secrets:

1. **Immediately rotate all exposed keys**
2. Remove the secrets from git history:
   ```bash
   git filter-branch --force --index-filter \
   'git rm --cached --ignore-unmatch path/to/file' \
   --prune-empty --tag-name-filter cat -- --all
   ```
3. Force push to update the remote repository:
   ```bash
   git push origin --force --all
   ```

### Reporting Security Issues

If you discover a security vulnerability, please email the repository maintainers directly instead of opening a public issue.
