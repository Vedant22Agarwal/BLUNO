# app/loader.py

import pandas as pd


class DataStore:
    def __init__(self, file_path: str):
        self.workbook = pd.ExcelFile(file_path)

        self.data = {}

        for sheet in self.workbook.sheet_names:
            self.data[sheet] = pd.read_excel(
                self.workbook,
                sheet_name=sheet
            )

    def get_sheet(self, sheet_name: str):
        return self.data.get(sheet_name)

    def get_sheet_names(self):
        return list(self.data.keys())