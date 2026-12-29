---
description: Connect Rami, with the GitHub App, the sign-in and a check that it works
---

# Set Up Rami

The plugin already includes the connection to Rami's server. Two steps are left, and both are the user's to do. Guide them through each one, then check the result.

## Step 1: Add the GitHub App

Ask the user to add the Rami GitHub App, named `rami-code-remeow`, to at least one repository on GitHub. Rami then reviews new pull requests in the repositories they chose.

## Step 2: Sign in

Ask the user to type `/mcp`, choose the Rami server, and sign in with GitHub in the browser page that opens.

## Step 3: Check

Call `get_usage`. It starts no review and changes nothing. A response with the plan and the remaining reviews means the connection works. Having no reviews left is a plan limit, not a connection problem.

If the current branch has an open pull request, offer `/rami-reviews:review`.

## If something fails

| What happens | What to do |
|---|---|
| The Rami tools are missing or ask for sign-in | Repeat step 2 |
| Rami can't access the repository | Repeat step 1 and include this repository |
| No pull request is found | Push the branch and open a pull request |
| Rami reports a limit | Use `/rami-reviews:usage` |
