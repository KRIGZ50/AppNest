from .config import RESEND_API_KEY
import resend

from .security import get_token


resend.api_key = RESEND_API_KEY

'''
def send_email(verification_code, email_id):
    return 443781'''


def send_email(verification_code, email_id):
    
    print("confirmation of mail sending... PT 2!")

    boxes = "".join(
        f'<span style="display:inline-flex;align-items:center;justify-content:center;'
        f'width:48px;height:56px;background:#0a0a0a;border-radius:10px;'
        f'font-size:26px;font-weight:700;color:#ffffff;margin:0 4px;">'
        f'{d}</span>'
        for d in verification_code
    )

    response = resend.Emails.send({
        "from": "AppNest <verification@mlzsattendance.store>",
        "to": [email_id],
        "subject": f"{verification_code} is your AppNest verification code",
        "html": f"""
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 440px; margin: 0 auto; background: #ffffff; border: 1px solid #e5e7eb; border-radius: 20px; overflow: hidden;">

            <!-- Top accent bar -->
            <div style="height: 4px; background: #0a0a0a;"></div>

            <div style="padding: 44px 36px 36px;">

                <!-- Logo + step -->
                <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 40px;">
                    <div style="display: flex; align-items: center; gap: 10px;">
                        <div style="width: 32px; height: 32px; background: #0a0a0a; border-radius: 8px; display: flex; align-items: center; justify-content: center;">
                            <span style="color: #fff; font-size: 14px; font-weight: 800;">A</span>
                        </div>
                        <span style="font-size: 14px; font-weight: 700; color: #0a0a0a; letter-spacing: -0.3px;">AppNest</span>
                    </div>
                    <div style="display: flex; align-items: center; gap: 6px;">
                        <span style="width: 20px; height: 20px; background: #0a0a0a; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 700; color: #fff;">1</span>
                        <span style="width: 20px; height: 20px; background: #f3f4f6; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 600; color: #9ca3af;">2</span>
                        <span style="width: 20px; height: 20px; background: #f3f4f6; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 600; color: #9ca3af;">3</span>
                    </div>
                </div>

                <!-- Copy -->
                <h1 style="font-size: 22px; font-weight: 700; color: #0a0a0a; letter-spacing: -0.5px; margin: 0 0 8px;">
                    Confirm your email
                </h1>
                <p style="font-size: 14px; color: #6b7280; line-height: 1.6; margin: 0 0 36px;">
                    Enter this code to finish setting up your account.
                </p>

                <!-- Code boxes -->
                <div style="text-align: center; margin-bottom: 36px;">
                    <div style="display: inline-block; padding: 20px 24px; background: #fafafa; border: 1px solid #f0f0f0; border-radius: 16px;">
                        {boxes}
                    </div>
                </div>

                <!-- Expiry -->
                <div style="text-align: center; margin-bottom: 40px;">
                    <span style="font-size: 12px; color: #9ca3af;">
                        &ensp;Expires in 10 minutes
                    </span>
                </div>

                <!-- Divider -->
                <div style="border-top: 1px solid #f3f4f6; padding-top: 24px;">

                    <div style="display: flex; align-items: flex-start; gap: 12px; margin-bottom: 20px;">
                        <div style="width: 28px; height: 28px; background: #f0fdf4; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
                            <span style="font-size: 12px;">✓</span>
                        </div>
                        <p style="font-size: 13px; color: #6b7280; line-height: 1.5; margin: 0;">
                            <strong style="color: #0a0a0a;">Don't share this code.</strong><br>
                            AppNest will never ask you for it.
                        </p>
                    </div>

                    <p style="font-size: 12px; color: #9ca3af; line-height: 1.5; margin: 0 0 28px;">
                        Didn't create an account? No action needed — this code will expire automatically.
                    </p>

                    <p style="font-size: 11px; color: #d1d5db; text-align: center; margin: 0;">
                        AppNest · No-reply · Do not forward
                    </p>
                </div>

            </div>
        </div>
        """
    })    