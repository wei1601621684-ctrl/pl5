# 彩票分析助手 · 手机网页版（GitHub 托管）

放上 GitHub 之后，手机浏览器打开一个网址就能用，**数据每天自动更新**，不再需要电脑、不需要手动补录。

---

## 一、这套东西是怎么运转的（一句话）

- 页面放在 GitHub Pages 上，手机随时能打开；
- GitHub 服务器每天 **21:40（北京时间）** 跑一次 `scripts/fetch_pl5.py`，带正确 Referer 去体彩网抓最新开奖，写回 `docs/data/pl5.json`；
- 手机打开页面时，用**同源**方式读这份 JSON（没有跨域问题，也不需要任何代理），自动合并进手机浏览器缓存并重算。

所以网址永远不会过期，期号永远是最新的。

---

## 二、上传步骤（只做一次，约 5 分钟）

1. 打开 https://github.com 注册或登录。
2. 右上角 **+** → **New repository**。
   - Repository name 随便填，例如 `pl5`
   - 选 **Public**（公开仓库才能免费用 Pages）
   - 点 **Create repository**。
3. 进入仓库后点 **uploading an existing file**（或 Add file → Upload files）。
4. 在电脑上打开本文件夹 `C:\Users\joho\Desktop\Lottery_App\github_pages`，
   **全选里面的全部内容**（含 `.github`、`docs`、`scripts`、README.md），直接拖进网页的上传区。
5. 等文件列表出现后，点下方绿色 **Commit changes**。
6. 点仓库顶部 **Settings** → 左侧 **Pages**
   - Source 选 **Deploy from a branch**
   - Branch 选 **main**，右侧目录选 **/docs**
   - 点 **Save**，等 1~2 分钟。
7. 回到 **Actions** 标签页，第一次会看到一个叫「每日更新开奖数据」的流程，点进去 → 右侧 **Run workflow** 手动跑一次（确认服务器能抓数据）。

完成后你的网址是：

```
https://你的用户名.github.io/pl5/
```

（`docs/index.html` 会自动成为首页，里面有两个 App 的入口）

---

## 三、手机上怎么用

1. 手机浏览器打开上面的网址 → 进「排列五」或「排四」。
2. 浏览器菜单里选 **添加到主屏幕**，以后像 App 一样一点就开。
3. 哪天想立刻刷新（不等 21:40），进页面点一次 **🔄 立即联网更新并重算**，会去拉最新的 `data/pl5.json`。

---

## 四、常见问题

**Q：页面打开了但期号还是旧的？**
点一次「🔄 立即联网更新并重算」。仍不动就去仓库 **Actions** 页看那次运行是不是红色失败（多半是体彩接口临时抽风），点 **Run workflow** 重跑即可。

**Q：`github.io` 在国内打不开或很慢？**
GitHub Pages 的域名在国内时不稳。同一份 `docs` 文件夹可以直接拖到 **Cloudflare Pages**（免费，域名 `xxx.pages.dev`，一般更快更稳），步骤：dash.cloudflare.com → Workers & Pages → Create → Pages → Upload assets → 上传 `docs` 文件夹。代码不用改，`data/pl5.json` 的相对路径是通用的。

**Q：想改抓取时间？**
编辑 `.github/workflows/update.yml` 里的 `cron: "40 13 * * *"`（UTC 时间）。要 22:10 就写 `10 14 * * *`。

**Q：数据会不会丢？**
`docs/data/pl5.json` 是仓库里的普通文件，每次提交都有历史版本，随时能回滚。

**Q：安全吗？**
公开仓库里只有历史开奖号码和页面代码，没有任何个人信息。页面内容仅作统计演示与娱乐参考，不构成投注建议。

---

## 五、文件说明

```
github_pages/
├─ .github/workflows/update.yml   每天 21:40 自动抓数据并提交
├─ scripts/fetch_pl5.py           抓取脚本（体彩官方接口 + 500.com 兜底，纯标准库）
├─ docs/
│  ├─ index.html                  入口页（两个 App 的按钮）
│  ├─ pl5.html                    排列五分析助手
│  ├─ p4.html                     排四分析助手
│  └─ data/pl5.json               全量历史（7804 期，Actions 每日覆盖）
└─ README.md                      本说明
```

本地重新生成（改了算法之后）：

```bat
cd C:\Users\joho\Desktop\Lottery_App
.\Lottery-main\venv\Scripts\python.exe build_two_mobile_apps.py --web github_pages\docs
```

只更新数据（本地手动跑一次，等同 Actions 干的事）：

```bat
.\Lottery-main\venv\Scripts\python.exe github_pages\scripts\fetch_pl5.py
```