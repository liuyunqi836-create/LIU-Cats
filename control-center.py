#!/usr/bin/python3
import os
import sys
from center.app import Application

if __name__ == '__main__':
    if os.geteuid() == 0:
        sys.exit('请以普通用户启动 LIU 控制中心')
    sys.exit(Application().run(sys.argv))
