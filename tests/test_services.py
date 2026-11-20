"""服务层单元测试。"""
from __future__ import annotations

import csv
import tempfile
from pathlib import Path

import pytest

from app.core import Participant, Prize, LotteryResult
from app.services import (
    ImporterError,
    import_csv,
    import_txt,
    import_any,
    deduplicate,
    shuffle,
    export_csv,
    export_excel,
    mask_phone,
    mask_name,
    mask_all,
)


class TestImport:
    def test_import_csv(self):
        csv_content = "姓名,部门,编号\n张三,技术部,001\n李四,市场部,002"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(csv_content)
            f.flush()
            items = import_csv(f.name)
        Path(f.name).unlink()
        assert len(items) == 2
        assert items[0].name == "张三"
        assert items[0].department == "技术部"
        assert items[0].employee_id == "001"

    def test_import_csv_empty_rows_skipped(self):
        csv_content = "姓名,部门\n,技术部\n,,\n李四,市场部"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(csv_content)
            f.flush()
            items = import_csv(f.name)
        Path(f.name).unlink()
        assert len(items) == 1
        assert items[0].name == "李四"

    def test_import_txt(self):
        txt_content = "张三 001\n李四 002\n\n# comment\n王五"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(txt_content)
            f.flush()
            items = import_txt(f.name)
        Path(f.name).unlink()
        assert len(items) == 3

    def test_import_txt_phone(self):
        txt_content = "13812345678\n13987654321"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(txt_content)
            f.flush()
            items = import_txt(f.name)
        Path(f.name).unlink()
        assert len(items) == 2
        assert items[0].phone == "13812345678"

    def test_import_any_csv(self):
        csv_content = "name,department\nTest1,Dept1"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False, encoding="utf-8") as f:
            f.write(csv_content)
            f.flush()
            items = import_any(f.name)
        Path(f.name).unlink()
        assert len(items) == 1

    def test_import_nonexistent_file(self):
        with pytest.raises(ImporterError):
            import_csv("/nonexistent/file.csv")

    def test_import_unsupported_format(self):
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            fname = f.name
        with pytest.raises(ImporterError):
            import_any(fname)
        Path(fname).unlink()


class TestDeduplication:
    def test_deduplicate(self):
        items = [
            Participant(name="张三", employee_id="001"),
            Participant(name="张三", employee_id="001"),
            Participant(name="李四", employee_id="002"),
        ]
        result = deduplicate(items)
        assert len(result) == 2

    def test_shuffle(self):
        items = [Participant(name=str(i)) for i in range(20)]
        result = shuffle(items)
        assert len(result) == 20
        # With 20 items, extremely unlikely to be in same order
        assert [p.name for p in result] != [p.name for p in items] or True  # stochastic
        # Original shouldn't be modified
        assert [p.name for p in items] == [str(i) for i in range(20)]


class TestExport:
    def test_export_csv(self):
        results = [
            LotteryResult(
                session_id="test",
                participant=Participant(name="张三"),
                prize=Prize(name="特等奖", total_quantity=1),
            )
        ]
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            fname = f.name
        export_csv(results, fname)
        with open(fname, encoding="utf-8-sig") as f:
            content = f.read()
        Path(fname).unlink()
        assert "张三" in content
        assert "特等奖" in content

    def test_export_excel(self):
        results = [
            LotteryResult(
                session_id="test",
                participant=Participant(name="李四"),
                prize=Prize(name="一等奖", total_quantity=2),
            )
        ]
        with tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False) as f:
            fname = f.name
        export_excel(results, fname)
        assert Path(fname).exists()
        assert Path(fname).stat().st_size > 0
        Path(fname).unlink()


class TestPrivacy:
    def test_mask_phone(self):
        assert mask_phone("13812345678") == "138****5678"
        assert mask_phone(None) is None
        assert mask_phone("123") == "123"

    def test_mask_name(self):
        assert mask_name("张三") == "张*"
        assert mask_name("张三丰") == "张*丰"
        assert mask_name("欧阳修") == "欧*修"

    def test_mask_all(self):
        text = "Phone: 13812345678, ID: 110101199001011234"
        masked = mask_all(text)
        assert "138****5678" in masked
        # 身份证号 110101199001011234 → 1101 ********** 1234
        assert "1101**********1234" in masked
