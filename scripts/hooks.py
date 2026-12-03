"""MkDocs 构建钩子。

首页英雄区与统计卡片是原始 HTML（Markdown 不处理），其中的 `xxx.md` 链接
不会被 MkDocs 转换成站点路径。站点启用目录式 URL，这里在页面写出前把
所有残留的 `.md` 链接改写为 `目录/` 形式，保证 GitHub（源文件）与站点都能用。
"""
import os
import re

_MD_LINK = re.compile(r'href=(["\']?)([^"\'<>#\s]+\.md)(#[^"\'<>]*)?\1')

# 资源版本号：CI 用提交 SHA，本地用固定值。避免浏览器缓存旧 CSS/JS 导致排版不一致。
_REV = os.environ.get("GITHUB_SHA", "")[:8] or "dev"
_ASSET_REV = re.compile(r'((?:\.\./)*assets/custom\.(?:css|js))(\?v=[^"\'\s>]*)?')


def on_post_page(output, **kwargs):
    def repl(m):
        anchor = m.group(3) or ""
        return 'href="{}/{}"'.format(m.group(2)[:-3], anchor)

    output = _MD_LINK.sub(repl, output)
    output = _ASSET_REV.sub(lambda m: '{}?v={}'.format(m.group(1), _REV), output)
    return output
