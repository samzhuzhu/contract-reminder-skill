"""
Excel处理模块 - 读取并解析Excel合同台账
"""
import openpyxl
from datetime import datetime
from typing import List, Dict, Optional
import os


class ExcelHandler:
    """Excel文件处理类"""
    
    # Excel列名映射
    COLUMN_MAPPING = {
        '合同名称': 'contract_name',
        '对方单位': 'party_name',
        '签约日期': 'sign_date',
        '到期日期': 'expire_date',
        '联系人': 'contact_person',
        '相关部门联系方式': 'department_contact',
        '合同相关部门': 'contract_department',
        '合同负责人': 'contract_manager',
        '负责人邮箱': 'manager_email',
        '负责人企业微信': 'manager_wechat',
    }
    
    def __init__(self):
        self.required_columns = list(self.COLUMN_MAPPING.keys())
    
    def validate_excel(self, file_path: str) -> tuple[bool, str]:
        """
        验证Excel文件是否有效

        Returns:
            (is_valid, message)
        """
        if not os.path.exists(file_path):
            return False, "文件不存在"

        if not file_path.endswith(('.xlsx', '.xls')):
            return False, "文件格式错误，请上传.xlsx或.xls文件"

        wb = None
        try:
            wb = openpyxl.load_workbook(file_path, read_only=True)
            if len(wb.sheetnames) == 0:
                return False, "Excel文件中没有工作表"

            ws = wb.active
            headers = [cell.value for cell in ws[1]]

            missing_columns = []
            for required in self.required_columns:
                if required not in headers:
                    missing_columns.append(required)

            if missing_columns:
                return False, f"Excel中缺少必要列: {', '.join(missing_columns)}"

            return True, "验证通过"

        except Exception as e:
            return False, f"Excel文件解析失败: {str(e)}"
        finally:
            if wb is not None:
                wb.close()
    
    def parse_excel(self, file_path: str) -> List[Dict]:
        """
        解析Excel文件，返回合同列表

        Args:
            file_path: Excel文件路径

        Returns:
            合同字典列表
        """
        contracts = []
        wb = None

        try:
            wb = openpyxl.load_workbook(file_path, read_only=True)
            ws = wb.active

            # 获取列名映射（列索引）
            headers = [cell.value for cell in ws[1]]
            column_indices = {}

            for col_name, field_name in self.COLUMN_MAPPING.items():
                if col_name in headers:
                    column_indices[field_name] = headers.index(col_name)

            # 读取数据行
            for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):
                contract = {}

                for field_name, col_idx in column_indices.items():
                    cell_value = row[col_idx].value

                    # 处理日期类型
                    if field_name in ['sign_date', 'expire_date'] and cell_value:
                        if isinstance(cell_value, datetime):
                            contract[field_name] = cell_value.strftime('%Y-%m-%d')
                        elif isinstance(cell_value, str):
                            # 尝试解析字符串日期
                            try:
                                parsed_date = datetime.strptime(cell_value, '%Y-%m-%d')
                                contract[field_name] = parsed_date.strftime('%Y-%m-%d')
                            except ValueError:
                                try:
                                    parsed_date = datetime.strptime(cell_value, '%Y/%m/%d')
                                    contract[field_name] = parsed_date.strftime('%Y-%m-%d')
                                except ValueError:
                                    contract[field_name] = str(cell_value)
                        else:
                            contract[field_name] = str(cell_value)
                    else:
                        contract[field_name] = str(cell_value) if cell_value else ''

                # 跳过空行
                if any(contract.values()):
                    contracts.append(contract)

            return contracts

        except Exception as e:
            raise Exception(f"解析Excel失败: {str(e)}")
        finally:
            if wb is not None:
                wb.close()
    
    def export_template(self, output_path: str) -> bool:
        """
        导出Excel模板文件
        
        Args:
            output_path: 输出文件路径
            
        Returns:
            是否成功
        """
        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "合同台账模板"
            
            # 写入表头
            for col_idx, col_name in enumerate(self.required_columns, start=1):
                ws.cell(row=1, column=col_idx, value=col_name)
            
            # 添加示例数据
            ws.cell(row=2, column=1, value="示例酒店IT服务合同")
            ws.cell(row=2, column=2, value="某某科技有限公司")
            ws.cell(row=2, column=3, value="2024-01-01")
            ws.cell(row=2, column=4, value="2025-12-31")
            ws.cell(row=2, column=5, value="张三")
            ws.cell(row=2, column=6, value="13800138000")
            ws.cell(row=2, column=7, value="信息技术部")
            ws.cell(row=2, column=8, value="李四")
            ws.cell(row=2, column=9, value="lisi@company.com")
            ws.cell(row=2, column=10, value="lisiwx")
            
            wb.save(output_path)
            return True
        
        except Exception as e:
            print(f"导出模板失败: {str(e)}")
            return False
    
    def get_sample_data(self) -> Dict:
        """
        获取示例合同数据
        
        Returns:
            示例合同字典
        """
        return {
            'contract_name': '示例酒店IT服务合同',
            'party_name': '某某科技有限公司',
            'sign_date': '2024-01-01',
            'expire_date': '2025-12-31',
            'contact_person': '张三',
            'department_contact': '13800138000',
            'contract_department': '信息技术部',
            'contract_manager': '李四',
            'manager_email': 'lisi@company.com',
            'manager_wechat': 'lisiwx'
        }
