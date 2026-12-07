# BINA Project Information Site — Deployment

This is a standalone static information page. It does not create the BINA API, database, or demo application.

## Deploy with Render

1. An authorized account holder signs in to Render and selects **New → Blueprint**.
2. Connect the public GitHub repository `moustfa83ilafe-blip/BINA-Platform`.
3. Set the Blueprint file path to `render.project-info.yaml`.
4. Review the single static service named `bina-project-info`, then approve creation.
5. After deployment succeeds, open the service's public `onrender.com` URL and test the Arabic, English, and French sections and every link.

The expected service URL is `https://bina-project-info.onrender.com`, subject to Render confirming or assigning that hostname.

## Notes

- The page is static and does not require a database, API secrets, or a VPS.
- The page links to the public GitHub repository, project briefs, committee walkthroughs, and video scripts.
- Video script links are documents, not published video files. Add actual video links after the videos have been recorded and hosted.
- The live demo link is intentionally not shown as active until the demo is deployed and verified.
- Render free services may have availability and usage limitations. Review the current plan before approving.
