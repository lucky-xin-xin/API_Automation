import shutil
import pytest
import os
import webbrowser
from conf.setting import REPORT_TYPE
# 新增导入
from common.semail import BuildEmail
import xml.etree.ElementTree as ET

def parse_test_results():
    """解析测试结果XML文件，提取测试统计数据"""
    try:
        # 解析JUnit XML测试结果文件
        tree = ET.parse('./report/results.xml')
        root = tree.getroot()
        
        # 初始化列表
        success_list = []
        failed_list = []
        error_list = []
        not_running_list = []
        
        # 遍历所有测试用例
        for testcase in root.findall('.//testcase'):
            name = testcase.get('name')
            classname = testcase.get('classname')
            
            # 检查是否有failure节点
            if testcase.find('failure') is not None:
                failed_list.append(f"{classname}.{name}")
            # 检查是否有error节点
            elif testcase.find('error') is not None:
                error_list.append(f"{classname}.{name}")
            # 没有错误或失败则认为是成功的
            else:
                success_list.append(f"{classname}.{name}")
        
        # 处理跳过的测试用例
        for skipped in root.findall('.//skipped/..'):
            name = skipped.get('name')
            classname = skipped.get('classname')
            not_running_list.append(f"{classname}.{name}")
            
        return success_list, failed_list, error_list, not_running_list
    except Exception as e:
        print(f"解析测试结果时出错: {e}")
        # 返回空列表作为默认值
        return [], [], [], []

def send_test_report_email():
    """发送测试报告邮件"""
    try:
        # 解析测试结果
        success_list, failed_list, error_list, not_running_list = parse_test_results()
        
        # 创建邮件发送实例并发送邮件
        email_sender = BuildEmail()
        email_sender.main(success_list, failed_list, error_list, not_running_list)
        print("测试报告邮件发送成功")
    except Exception as e:
        print(f"发送邮件过程中出现错误: {e}")

if __name__ == '__main__':

    if REPORT_TYPE == 'allure':
        pytest.main(
            ['-s', '-v', '--alluredir=./report/temp', './testcase', '--clean-alluredir',
             '--junitxml=./report/results.xml'])

        shutil.copy('./environment.xml', './report/temp')
        # 发送测试报告邮件
        send_test_report_email()
        os.system(f'allure serve ./report/temp')

    elif REPORT_TYPE == 'tm':
        pytest.main(['-vs', '--pytest-tmreport-name=testReport.html', '--pytest-tmreport-path=./report/tmreport'])
        webbrowser.open_new_tab(os.getcwd() + '/report/tmreport/testReport.html')
        # 发送测试报告邮件
        send_test_report_email()
