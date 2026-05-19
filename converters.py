import json
import toml
import yaml
from bs4 import BeautifulSoup
from core import Converter, register, logging_decorator

# ==========================================
# 1. JSON <-> TOML
# ==========================================
@register
class JsonToToml(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("json", "toml")

    @logging_decorator
    def convert(self, input_data: str) -> str:
        data = json.loads(input_data)
        return toml.dumps(data)

@register
class TomlToJson(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("toml", "json")

    @logging_decorator
    def convert(self, input_data: str) -> str:
        data = toml.loads(input_data)
        return json.dumps(data)

# ==========================================
# 2. TOML <-> YAML
# ==========================================
@register
class TomlToYaml(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("toml", "yaml")

    def convert(self, input_data: str) -> str:
        data = toml.loads(input_data)
        return yaml.dump(data, allow_unicode=True)

@register
class YamlToToml(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("yaml", "toml")

    def convert(self, input_data: str) -> str:
        data = yaml.safe_load(input_data)
        return toml.dumps(data)

# ==========================================
# 3. YAML <-> HTML5 (Definition List)
# ==========================================
@register
class YamlToHtml(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("yaml", "html")

    def _dict_to_dl(self, data) -> str:
        if isinstance(data, dict):
            res = "<dl>"
            for k, v in data.items():
                res += f"<dt>{k}</dt><dd>{self._dict_to_dl(v)}</dd>"
            res += "</dl>"
            return res
        elif isinstance(data, list):
            res = "<ul>"
            for item in data:
                res += f"<li>{self._dict_to_dl(item)}</li>"
            res += "</ul>"
            return res
        else:
            return str(data)

    def convert(self, input_data: str) -> str:
        data = yaml.safe_load(input_data)
        return self._dict_to_dl(data)

@register
class HtmlToYaml(Converter):
    @property
    def supported_formats(self) -> tuple[str, str]:
        return ("html", "yaml")

    def _parse_element(self, element):
        if isinstance(element, str):
            return element.strip()
            
        # 處理 <dl> 轉成 Python dict
        if element.name == "dl":
            res = {}
            dts = element.find_all("dt", recursive=False)
            dds = element.find_all("dd", recursive=False)
            for dt, dd in zip(dts, dds):
                key = dt.get_text().strip()
                child = dd.find(["dl", "ul"], recursive=False)
                if child:
                    res[key] = self._parse_element(child)
                else:
                    res[key] = dd.get_text().strip()
            return res
            
        # 處理 <ul> 轉成 Python list
        elif element.name == "ul":
            res = []
            lis = element.find_all("li", recursive=False)
            for li in lis:
                child = li.find(["dl", "ul"], recursive=False)
                if child:
                    res.append(self._parse_element(child))
                else:
                    res.append(li.get_text().strip())
            return res
            
        return element.get_text().strip()

    def convert(self, input_data: str) -> str:
        soup = BeautifulSoup(input_data, "html.parser")
        root_dl = soup.find("dl")
        if not root_dl:
            return yaml.dump({}, allow_unicode=True)
        data = self._parse_element(root_dl)
        return yaml.dump(data, allow_unicode=True)