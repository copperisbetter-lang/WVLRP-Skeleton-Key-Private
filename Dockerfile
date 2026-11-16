FROM node:22-alpine
WORKDIR /app
COPY dad24-server.mjs ./dad24-server.mjs
COPY Character-Vault/Cecil-1/stage24-cut-model-and-viewer/Dad_Stage24_Original_Dad_Shoulder_G9_CUT_3D_Viewer.html ./Character-Vault/Cecil-1/stage24-cut-model-and-viewer/Dad_Stage24_Original_Dad_Shoulder_G9_CUT_3D_Viewer.html
COPY Character-Vault/Cecil-1/stage24-secure-pages/STAGE24_VIEWER_KEY_PRIVATE.txt ./Character-Vault/Cecil-1/stage24-secure-pages/STAGE24_VIEWER_KEY_PRIVATE.txt
ENV NODE_ENV=production
EXPOSE 3000
CMD ["node","dad24-server.mjs"]
