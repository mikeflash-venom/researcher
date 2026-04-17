import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI()

# 添加 CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应指定具体域名，如 http://localhost:8080
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# 环境变量
BASE_URL = os.getenv("BASE_URL", "http://localhost:9000")
API_KEY = os.getenv("API_KEY", "sk-SqWRGbOyR8WguubuS5XY9yo9RXqzD343bQ2C2m2kZ3h3DDbr")

# 数据模型
class HealthLog(BaseModel):
    lick_count: int
    duration: float
    mood: str
    message: Optional[str] = None
    timestamp: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status: str = "待回复"
    diagnosis: Optional[str] = None
    doctor_reply: Optional[str] = None
    log_id: str = str(uuid.uuid4())

class DoctorReply(BaseModel):
    reply: str

# 模拟数据库
health_logs: List[HealthLog] = []

# 模拟 AI 诊断逻辑
def generate_ai_diagnosis(log):
    if log.lick_count > 20 or log.duration > 10:
        return "可能存在过度舔毛行为，建议观察或咨询兽医。"
    elif log.mood in ["anxious", "depressed"] and log.lick_count > 10:
        return "情绪异常可能导致舔毛增加，建议关注猫咪心理健康。"
    else:
        return "当前数据正常，无明显异常。"

# 显式处理 OPTIONS 请求
@app.options("/api/health_log")
async def options_health_log():
    return JSONResponse(status_code=200, content={})

# 主人端：提交健康日志
@app.post("/api/health_log")
async def submit_health_log(log: HealthLog):
    log.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log.log_id = str(uuid.uuid4())
    # 生成 AI 诊断
    log.diagnosis = generate_ai_diagnosis(log)
    print(f"Received log: {log.dict()}")  # 调试输出
    health_logs.append(log)
    return {"message": "健康日志提交成功", "log_id": log.log_id}

# 主人端：获取历史记录
@app.get("/api/health_logs")
async def get_health_logs():
    return health_logs

# 医生端：获取新病例（未回复的日志）
@app.get("/api/new_cases")
async def get_new_cases():
    new_cases = [log for log in health_logs if log.status == "待回复"]
    return {"new_cases_count": len(new_cases), "new_cases": new_cases}

# 医生端：获取病例详情
@app.get("/api/case/{log_id}")
async def get_case_details(log_id: str):
    for log in health_logs:
        if log.log_id == log_id:
            return log
    raise HTTPException(status_code=404, detail="病例未找到")

# 医生端：提交回复
@app.post("/api/doctor_reply/{log_id}")
async def submit_doctor_reply(log_id: str, reply: DoctorReply):
    for log in health_logs:
        if log.log_id == log_id:
            log.doctor_reply = reply.reply
            log.diagnosis = reply.reply  # 医生回复覆盖 AI 诊断
            log.status = "已回复"
            return {"message": "回复提交成功", "log_id": log_id}
    raise HTTPException(status_code=404, detail="日志未找到")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)


# import os
# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# from typing import List, Optional
# from datetime import datetime
# import uuid
#
# app = FastAPI()
#
# # 添加 CORS 中间件
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],  # 生产环境中应指定具体域名，如 http://localhost:8080
#     allow_credentials=True,
#     allow_methods=["GET", "POST", "OPTIONS"],
#     allow_headers=["*"],
# )
#
# # 环境变量
# BASE_URL = os.getenv("BASE_URL", "http://localhost:9000")
# API_KEY = os.getenv("API_KEY", "sk-SqWRGbOyR8WguubuS5XY9yo9RXqzD343bQ2C2m2kZ3h3DDbr")
#
# # 数据模型
# class HealthLog(BaseModel):
#     lick_count: int
#     duration: float
#     mood: str
#     message: Optional[str] = None
#     timestamp: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#     status: str = "待回复"
#     diagnosis: Optional[str] = None
#     doctor_reply: Optional[str] = None
#     log_id: str = str(uuid.uuid4())
#
# class DoctorReply(BaseModel):
#     reply: str
#
# # 模拟数据库
# health_logs: List[HealthLog] = []
#
# # 模拟 AI 诊断逻辑 (移除 API 调用，恢复硬编码)
# def generate_ai_diagnosis(log):
#     print(f"Generating diagnosis for log: {log.dict()}")  # 调试信息
#     if log.lick_count > 20 or log.duration > 10:
#         return "可能存在过度舔毛行为，建议观察或咨询兽医。"
#     elif log.mood in ["anxious", "depressed"] and log.lick_count > 10:
#         return "情绪异常可能导致舔毛增加，建议关注猫咪心理健康。"
#     else:
#         return "当前数据正常，无明显异常。"
#
# # 显式处理 OPTIONS 请求
# @app.options("/api/health_log")
# async def options_health_log():
#     return JSONResponse(status_code=200, content={})
#
# # 主人端：提交健康日志
# @app.post("/api/health_log")
# async def submit_health_log(log: HealthLog):
#     log.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
#     log.log_id = str(uuid.uuid4())
#     # 生成 AI 诊断
#     log.diagnosis = generate_ai_diagnosis(log)
#     print(f"Received and processed log: {log.dict()}")  # 调试信息
#     health_logs.append(log)
#     return {"message": "健康日志提交成功", "log_id": log.log_id}
#
# # 主人端：获取历史记录
# @app.get("/api/health_logs")
# async def get_health_logs():
#     return health_logs
#
# # 医生端：获取新病例（未回复的日志）
# @app.get("/api/new_cases")
# async def get_new_cases():
#     new_cases = [log for log in health_logs if log.status == "待回复"]
#     return {"new_cases_count": len(new_cases), "new_cases": new_cases}
#
# # 医生端：获取病例详情
# @app.get("/api/case/{log_id}")
# async def get_case_details(log_id: str):
#     for log in health_logs:
#         if log.log_id == log_id:
#             return log
#     raise HTTPException(status_code=404, detail="病例未找到")
#
# # 医生端：提交回复
# @app.post("/api/doctor_reply/{log_id}")
# async def submit_doctor_reply(log_id: str, reply: DoctorReply):
#     for log in health_logs:
#         if log.log_id == log_id:
#             log.doctor_reply = reply.reply
#             log.diagnosis = reply.reply  # 医生回复覆盖 AI 诊断
#             log.status = "已回复"
#             return {"message": "回复提交成功", "log_id": log_id}
#     raise HTTPException(status_code=404, detail="日志未找到")
#
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=9000)