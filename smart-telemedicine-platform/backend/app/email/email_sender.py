
import logging
import smtplib
import ssl

from email.message import EmailMessage
from html import escape

from app.core.config import settings


logger = logging.getLogger(__name__)


def send_password_reset_email(
    recipient_email: str,
    otp: str,
) -> None:

    # 1. Validate OTP
    if not otp.isdigit() or len(otp) != 6:
        raise ValueError("Invalid password reset OTP")

    # 2. Create email message
    message = EmailMessage()

    message["Subject"] = "Your STVCP Password Reset Code"

    message["From"] = (
        f"{settings.SMTP_FROM_NAME} "
        f"<{settings.SMTP_FROM_EMAIL}>"
    )

    message["To"] = recipient_email

    # 3. Email expiry duration
    expiry_minutes = settings.PASSWORD_RESET_EXPIRE_MINUTES

    # 4. Plain text email
    plain_text = f"""
Hello,

We received a request to reset your STVCP account password.

Your password reset code is:

{otp}

This code will expire in {expiry_minutes} minutes.

If you did not request this password reset,
please ignore this email.

Regards,
STVCP Support Team
"""

    message.set_content(plain_text)

    # 5. HTML email
    html_content = f"""
    <html>
        <body style="font-family: Arial, sans-serif;">

            <h2>STVCP Password Reset</h2>

            <p>Hello,</p>

            <p>
                We received a request to reset your
                STVCP account password.
            </p>

            <p>Your password reset code is:</p>

            <div style="
                font-size: 28px;
                font-weight: bold;
                letter-spacing: 6px;
                padding: 12px;
            ">
                {escape(otp)}
            </div>

            <p>
                This code will expire in
                <strong>{expiry_minutes} minutes</strong>.
            </p>

            <p>
                If you did not request this password reset,
                please ignore this email.
            </p>

            <p>
                Regards,<br>
                STVCP Support Team
            </p>

        </body>
    </html>
    """

    message.add_alternative(
        html_content,
        subtype="html",
    )

    # 6. Secure SSL context
    context = ssl.create_default_context()

    try:

        # 7. Connect to SMTP server
        with smtplib.SMTP(
            settings.SMTP_HOST,
            settings.SMTP_PORT,
            timeout=20,
        ) as server:

            # 8. Start TLS encryption
            server.starttls(context=context)

            # 9. Authenticate SMTP account
            server.login(
                settings.SMTP_USERNAME,
                settings.SMTP_PASSWORD,
            )

            # 10. Send email
            server.send_message(message)

        logger.info(
            "Password reset email sent successfully"
        )

    except (smtplib.SMTPException, OSError) as error:

        logger.exception(
            "Failed to send password reset email"
        )

        raise RuntimeError(
            "Unable to send password reset email"
        ) from error
