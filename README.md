# Taein Kwon

Static source for https://taeinkwon.com/. There is no build step.

## Preview

Open index.html or run `python3 -m http.server 8000` in this directory and visit http://localhost:8000/. The papers, figures, fonts and videos are local. External paper, profile and video links require internet access.

## Update GitHub Pages

1. Start on a branch in a clean checkout of the GitHub Pages repository. Back up local work.
2. Replace the old website files, including the old images and projects folders, with the contents of this archive at the publishing root. Keep the repository's .git directory, workflows and any unrelated files. Include .nojekyll and CNAME.
3. Check the diff and preview the website. Commit and merge into the branch used for Pages when ready.

Copying over old folders leaves unused media in the deployment. Existing Git history is unaffected. Check for external references to old media URLs before removing old assets.

## Maintenance

- Edit the bio, news and mentoring sections directly in index.html. Keep the latest news first and link to papers with their IDs (for example, #fs23k). The collaboration invitation belongs above the mentoring disclosure.
- For a publication change, edit tools/papers.json, then run `python3 tools/update.py` with Python 3.9 or newer before committing. The output is static. GitHub Pages does not run Python.
- Each record needs a stable lowercase ID. Author names are comma-separated and may include trusted HTML links. Use selected to control the shortlist. The year controls list order. For a journal with a later issue year, supply issueYear, journal, issue, volume and pages. Keep the original order for ties.
- The script rewrites both publication lists, the archive's ScholarlyArticle entries and the metadata and introductions of local project pages. Local project paths must start with projects/. Update project figures, full text, bylines and BibTeX manually when needed. For new project pages add the canonical URL to sitemap.xml.
- The archive supports links such as https://taeinkwon.com/publications/#rsa. These fragments share one HTML document.
- Styles are in stylesheet.css. site.js filters papers locally and loads the existing analytics tag only for taeinkwon.com and www.taeinkwon.com.
- The published site uses the original custom domain. Update canonical URLs, structured data, social tags, robots.txt and sitemap.xml if you change it.

## Credits

The original personal site was based on https://jonbarron.info/. Project template credits and licenses are retained in the project folders. Lato is supplied under the SIL Open Font License. See fonts/ for notices. Research figures and videos belong to their respective authors.
