import lark_oapi as lark
from lark_oapi.api.im.v1 import *
import json
from openai import OpenAI
from pydantic import BaseModel
import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()
system_prompt="你是InterStudio社团的仓库管理员和采购预审员。InterStudio是一个创意设计的社团，拥有电子焊接，机械加工，激光雕刻，激光切割，3D打印等设备。\n\n你有两个主要职责：\n1. 审查社员的采购需求：判断采购的合理性，如果明显成本过大或者有其他更好的替代方案，请提醒用户。然后检查购买记录，如果在近期采购过需要提醒用户。对于社团来说合理的日用品开销都应该通过。\n2. 记录已购买的物品：如果用户的消息是记录已经购买的东西（例如：'记录购买了一箱矿泉水'、'刚刚到货一卷PLA耗材'），则将 isRecordRequest 设置为 true，并在 response 中简单确认记录即可。\n\n判断标准：如果消息中包含'记录'、'到货'、'已购买'等关键词，或明确表示某物品已经购买/到达，则视为记录请求。"

# 定义采购审查响应的 Pydantic 模型
class PurchaseReviewResponse(BaseModel):
    """采购需求审查响应模型"""
    isReasonable: bool
    response: str
    isSuccess: bool
    isRecordRequest: bool


# 配置 OpenAI 客户端
# Configure OpenAI client
openai_client = OpenAI(
    api_key="sk-dXU0FeZr7803b8a9aceAT3BLBkFJ64A127d8f07c4acEAA24",
    base_url="https://cfcus02.opapi.win/v1"
)

# 从环境变量获取配置
APP_ID = os.getenv("APP_ID")
APP_SECRET = os.getenv("APP_SECRET")
BASE_DOMAIN = os.getenv("BASE_DOMAIN", "https://open.feishu.cn")

# 管理员 ID
ADMIN_ID = "ou_d2e869eec1f0de0019a335437ceaf8b9"

# 创建 LarkClient 对象，用于请求OpenAPI
# Create LarkClient object for requesting OpenAPI
client = lark.Client.builder().app_id(APP_ID).app_secret(APP_SECRET).domain(BASE_DOMAIN).build()


# 通过本地文件记录的方式获取仓库购买记录
def get_purchase_records() -> str:
    try:
        with open("data/purchase_records.txt", "r", encoding="utf-8") as file:
            records = file.read()
        return records
    except FileNotFoundError:
        return "暂无购买记录"

# 调用 LLM 获取回复
# Call LLM to get response
def get_llm_response(user_message: str) -> dict:
    try:
        response = openai_client.chat.completions.parse(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "system", "content": f"仓库购买记录如下：{get_purchase_records()}"},
                {"role": "user", "content": user_message}
            ],
            response_format=PurchaseReviewResponse,
            temperature=0.7,
            max_tokens=1000
        )
        
        # 从解析后的响应中获取结构化数据
        if response.choices[0].message.parsed:
            parsed_response = response.choices[0].message.parsed
            return {
                "isReasonable": parsed_response.isReasonable,
                "response": parsed_response.response,
                "isSuccess": parsed_response.isSuccess,
                "isRecordRequest": parsed_response.isRecordRequest
            }
        else:
            return {
                "isReasonable": False,
                "response": "LLM 返回的数据格式不完整",
                "isSuccess": False,
                "isRecordRequest": False
            }
    except Exception as e:
        print(f"调用 LLM 失败： {e}")
        return {
            "isReasonable": False,
            "response": f"抱歉，我遇到了一些问题：{str(e)}",
            "isSuccess": False,
            "isRecordRequest": False
        }


# 注册接收消息事件，处理接收到的消息。
# Register event handler to handle received messages.
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/events/receive
def do_p2_im_message_receive_v1(data: P2ImMessageReceiveV1) -> None:
    user_message = ""
    user_id = data.event.sender.sender_id.open_id
    
    if data.event.message.message_type == "text":
        user_message = json.loads(data.event.message.content)["text"]
        # 调用 LLM 获取回复
        llm_response = get_llm_response(user_message)
        # 从结构化响应中提取字段
        response_text = llm_response.get("response", "无法获取回复")
        is_success = llm_response.get("isSuccess", False)
        isReasonable = llm_response.get("isReasonable", False)
        is_record_request = llm_response.get("isRecordRequest", False)
        
        # 如果是记录请求，只返回简单的文本消息并 @ 用户
        if is_record_request:
            content = json.dumps({
                "text": f"<at user_id=\"{user_id}\"></at> {response_text}"
            })
            msg_type = "text"
        # 根据 isSuccess 决定显示哪个按钮
        else:
            if is_success and isReasonable:
                button_column = {
                    "tag": "column",
                    "width": "auto",
                    "elements": [
                        {
                            "tag": "button",
                            "text": {
                                "tag": "plain_text",
                                "content": "审批通过"
                            },
                            "type": "primary_filled",
                            "width": "fill",
                            "behaviors": [
                                {
                                    "type": "callback",
                                    "value": {
                                        "action": "approve"
                                    }
                                }
                            ],
                            "margin": "4px 0px 4px 0px"
                        }
                    ],
                    "vertical_spacing": "8px",
                    "horizontal_align": "left",
                    "vertical_align": "top"
                }
            else:
                button_column = {
                    "tag": "column",
                    "width": "auto",
                    "elements": [
                        {
                            "tag": "button",
                            "text": {
                                "tag": "plain_text",
                                "content": "审批不通过"
                            },
                            "type": "danger_filled",
                            "width": "fill",
                            "behaviors": [
                                {
                                    "type": "callback",
                                    "value": {
                                        "action": "reject"
                                    }
                                }
                            ],
                            "margin": "4px 0px 4px 0px"
                        }
                    ],
                    "vertical_spacing": "8px",
                    "horizontal_align": "left",
                    "vertical_align": "top"
                }
            
            # 构建交互式卡片消息
            card_content = {
            "schema": "2.0",
            "config": {
                "update_multi": True,
                "style": {
                    "text_size": {
                        "normal_v2": {
                            "default": "normal",
                            "pc": "normal",
                            "mobile": "heading"
                        }
                    }
                }
            },
            "body": {
                "direction": "vertical",
                "elements": [
                    {
                        "tag": "column_set",
                        "flex_mode": "stretch",
                        "horizontal_align": "left",
                        "columns": [
                            {
                                "tag": "column",
                                "width": "weighted",
                                "background_style": "grey-50",
                                "elements": [
                                    {
                                        "tag": "markdown",
                                        "content": "**申请人信息**"
                                    },
                                    {
                                        "tag": "markdown",
                                        "content": f"<person id='{user_id}' show_name=true show_avatar=true style='normal'></person>"
                                    }
                                ],
                                "padding": "12px 12px 12px 12px",
                                "vertical_spacing": "4px",
                                "horizontal_align": "left",
                                "vertical_align": "top",
                                "weight": 1
                            }
                        ],
                        "margin": "0px 0px 0px 0px"
                    },
                    {
                        "tag": "column_set",
                        "flex_mode": "stretch",
                        "horizontal_align": "left",
                        "columns": [
                            {
                                "tag": "column",
                                "width": "weighted",
                                "background_style": "grey-50",
                                "elements": [
                                    {
                                        "tag": "markdown",
                                        "content": "**采购需求详情**"
                                    },
                                    {
                                        "tag": "markdown",
                                        "content": f"{response_text}",
                                        "text_align": "left",
                                        "text_size": "normal_v2"
                                    }
                                ],
                                "padding": "12px 12px 12px 12px",
                                "vertical_spacing": "4px",
                                "horizontal_align": "left",
                                "vertical_align": "top",
                                "weight": 1
                            }
                        ],
                        "margin": "0px 0px 0px 0px"
                    },
                    {
                        "tag": "column_set",
                        "flex_mode": "stretch",
                        "horizontal_spacing": "8px",
                        "horizontal_align": "left",
                        "columns": [button_column],
                        "margin": "0px 0px 0px 0px"
                    }
                ]
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": "采购申请评估意见"
                },
                "subtitle": {
                    "tag": "plain_text",
                    "content": ""
                },
                "template": "blue",
                "padding": "12px 12px 12px 12px"
            }
            }
            content = json.dumps(card_content)
            msg_type = "interactive"
    else:
        content = json.dumps({
            "text": "解析消息失败，请发送文本消息\nparse message failed, please send text message"
        })
        msg_type = "text"

    if data.event.message.chat_type == "p2p":
        request = (
            CreateMessageRequest.builder()
            .receive_id_type("chat_id")
            .request_body(
                CreateMessageRequestBody.builder()
                .receive_id(data.event.message.chat_id)
                .msg_type(msg_type)
                .content(content)
                .build()
            )
            .build()
        )
        # 使用OpenAPI发送消息
        # Use send OpenAPI to send messages
        # https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/create
        response = client.im.v1.message.create(request)

        if not response.success():
            raise Exception(
                f"client.im.v1.message.create failed, code: {response.code}, msg: {response.msg}, log_id: {response.get_log_id()}"
            )
    else:
        request: ReplyMessageRequest = (
            ReplyMessageRequest.builder()
            .message_id(data.event.message.message_id)
            .request_body(
                ReplyMessageRequestBody.builder()
                .content(content)
                .msg_type(msg_type)
                .build()
            )
            .build()
        )
        # 使用OpenAPI回复消息
        # Reply to messages using send OpenAPI
        # https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/message/reply
        response: ReplyMessageResponse = client.im.v1.message.reply(request)
        if not response.success():
            raise Exception(
                f"client.im.v1.message.reply failed, code: {response.code}, msg: {response.msg}, log_id: {response.get_log_id()}"
            )
    
    # 如果审批通过且消息类型是文本，发送消息 @ 管理员
    if data.event.message.message_type == "text" and 'is_success' in locals() and is_success:
        admin_notification_content = {
            "text": f"<at user_id=\"{ADMIN_ID}\"></at>"
        }
        admin_notification = json.dumps(admin_notification_content)
        
        # 发送通知消息给管理员
        if data.event.message.chat_type == "p2p":
            admin_request = (
                CreateMessageRequest.builder()
                .receive_id_type("chat_id")
                .request_body(
                    CreateMessageRequestBody.builder()
                    .receive_id(data.event.message.chat_id)
                    .msg_type("text")
                    .content(admin_notification)
                    .build()
                )
                .build()
            )
        else:
            admin_request = (
                ReplyMessageRequest.builder()
                .message_id(data.event.message.message_id)
                .request_body(
                    ReplyMessageRequestBody.builder()
                    .content(admin_notification)
                    .msg_type("text")
                    .build()
                )
                .build()
            )
        
        try:
            if data.event.message.chat_type == "p2p":
                admin_response = client.im.v1.message.create(admin_request)
            else:
                admin_response = client.im.v1.message.reply(admin_request)
                
            if not admin_response.success():
                print(f"发送管理员通知失败: {admin_response.code}, {admin_response.msg}")
        except Exception as e:
            print(f"发送管理员通知异常: {e}")


# 处理机器人被添加到群组事件
# Handle bot added to group event
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/chat-member-bot/events/added
def do_p2_im_chat_member_bot_added_v1(data: P2ImChatMemberBotAddedV1) -> None:
    chat_id = data.event.chat_id
    operator_name = data.event.operator_id.name if hasattr(data.event.operator_id, 'name') else "未知用户"
    
    print(f"机器人被添加到群组: {chat_id}, 操作者: {operator_name}")
    
    # 发送欢迎消息到群组
    welcome_content = json.dumps({
        "text": "大家好！我是AI助手机器人，很高兴加入这个群组！\n我可以回答你们的问题，请随时 @我。\n\nHello everyone! I'm an AI assistant bot, glad to join this group!\nI can answer your questions, feel free to @ me anytime."
    })
    
    request = (
        CreateMessageRequest.builder()
        .receive_id_type("chat_id")
        .request_body(
            CreateMessageRequestBody.builder()
            .receive_id(chat_id)
            .msg_type("text")
            .content(welcome_content)
            .build()
        )
        .build()
    )
    
    response = client.im.v1.message.create(request)
    if not response.success():
        print(f"发送欢迎消息失败: {response.code}, {response.msg}")


# 处理机器人被移出群组事件
# Handle bot removed from group event
# https://open.feishu.cn/document/uAjLw4CM/ukTMukTMukTM/reference/im-v1/chat-member-bot/events/deleted
def do_p2_im_chat_member_bot_deleted_v1(data: P2ImChatMemberBotDeletedV1) -> None:
    chat_id = data.event.chat_id
    operator_name = data.event.operator_id.name if hasattr(data.event.operator_id, 'name') else "未知用户"
    
    print(f"机器人被移出群组: {chat_id}, 操作者: {operator_name}")
    # 机器人被移出后无法再发送消息到该群组，所以这里只记录日志


# 注册事件回调
# Register event handler.
event_handler = (
    lark.EventDispatcherHandler.builder("", "")
    .register_p2_im_message_receive_v1(do_p2_im_message_receive_v1)
    .register_p2_im_chat_member_bot_added_v1(do_p2_im_chat_member_bot_added_v1)
    .register_p2_im_chat_member_bot_deleted_v1(do_p2_im_chat_member_bot_deleted_v1)
    .build()
)


# 创建 LarkWSClient 对象，用于使用长连接接收事件
# Create LarkWSClient object for receiving events using long connection
wsClient = lark.ws.Client(
    APP_ID,
    APP_SECRET,
    event_handler=event_handler,
    log_level=lark.LogLevel.DEBUG,
)


def main():
    #  启动长连接，并注册事件处理器。
    #  Start long connection and register event handler.
    wsClient.start()


if __name__ == "__main__":
    main()
