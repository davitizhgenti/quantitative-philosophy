#!/bin/sh
# Puts the text and code on GitHub (branch main), and the finished website on branch gh-pages, which holds only the website.
set -e
top=$(git rev-parse --show-toplevel); site="$top/tech/build/public"
git remote get-url origin >/dev/null
# A commit's email address is public for ever, so only GitHub's no-reply addresses may go out.
if git log --format='%ae%n%ce' main | grep -v '@users.noreply.github.com$'; then echo "Not published: these addresses in the commits are private."; exit 1; fi
git push -q origin main
touch "$site/.nojekyll"
export GIT_INDEX_FILE="$top/tech/build/site.index"; rm -f "$GIT_INDEX_FILE"
git --git-dir="$top/.git" --work-tree="$site" add -Af .
tree=$(git write-tree); rm -f "$GIT_INDEX_FILE"
old=$(git ls-remote origin refs/heads/gh-pages | cut -f1)
[ -z "$old" ] || git fetch -q origin gh-pages
new=$(git commit-tree "$tree" ${old:+-p "$old"} -m "The website, made from $(git rev-parse --short main)")
git push -q origin "$new:refs/heads/gh-pages"
echo "published: https://davitizhgenti.github.io/quantitative-philosophy/"
