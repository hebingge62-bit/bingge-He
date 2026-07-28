from flask_wtf import FlaskForm
from wtforms import TextAreaField, FloatField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange

class ReviewForm(FlaskForm):
    rating = FloatField('Rating', validators=[
        DataRequired(),
        NumberRange(min=0, max=5, message='Rating must be between 0 and 5')
    ])
    comment = TextAreaField('Comment', validators=[
        DataRequired(),
        Length(min=10, max=500, message='Comment must be between 10 and 500 characters')
    ])
    submit = SubmitField('Submit Review')