// Licensed under GPLv2 or any later version.
package org.citra.citra_emu.overlay

import android.content.Context
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.LightingColorFilter
import android.graphics.Paint
import android.graphics.Shader
import android.graphics.Typeface
import android.util.AttributeSet
import android.widget.FrameLayout
import kotlin.math.roundToInt
import org.citra.citra_emu.R

/** Four emulator actions placed in the unused area below the Graphite controls. */
class GraphiteShortcuts(context: Context, attrs: AttributeSet?) : FrameLayout(context, attrs) {
    val pause = key(R.string.graphite_pause, R.drawable.ic_pause)
    val states = key(R.string.graphite_states, R.drawable.ic_save)
    val turbo = key(R.string.graphite_turbo, R.drawable.ic_graphite_turbo)
    val menu = key(R.string.graphite_menu, R.drawable.ic_graphite_menu)
    private val leftEdges = intArrayOf(102, 396, 948, 1242)

    private fun key(label: Int, icon: Int) =
        Key(context).apply { legend(label, icon); addView(this) }

    fun setPaused(paused: Boolean) {
        pause.legend(
            if (paused) R.string.graphite_resume else R.string.graphite_pause,
            if (paused) R.drawable.ic_play else R.drawable.ic_pause
        )
        pause.isSelected = paused
    }

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        val width = MeasureSpec.getSize(widthMeasureSpec)
        val height = MeasureSpec.getSize(heightMeasureSpec)
        val scale = minOf(width / 1600f, height / 2560f)
        setMeasuredDimension(width, height)
        for (index in 0 until childCount) {
            getChildAt(index).measure(
                MeasureSpec.makeMeasureSpec((256 * scale).roundToInt(), MeasureSpec.EXACTLY),
                MeasureSpec.makeMeasureSpec((152 * scale).roundToInt(), MeasureSpec.EXACTLY)
            )
        }
    }

    override fun onLayout(changed: Boolean, l: Int, t: Int, r: Int, b: Int) {
        val scale = minOf(width / 1600f, height / 2560f)
        val originX = (width - 1600 * scale) / 2
        val top = ((height - 2560 * scale) / 2 + 2228 * scale).roundToInt()
        for (index in leftEdges.indices) {
            val key = getChildAt(index)
            val left = (originX + leftEdges[index] * scale).roundToInt()
            key.layout(left, top, left + key.measuredWidth, top + key.measuredHeight)
        }
    }

    class Key(context: Context) : androidx.appcompat.widget.AppCompatButton(context) {
        private val ink = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)
        }
        private val cap = requireNotNull(context.getDrawable(R.drawable.graphite_shortcut_cap)).mutate()
        private val pressedShade = LightingColorFilter(0xffe3e3e3.toInt(), 0)
        private val seat = LinearGradient(94f, 26f, 162f, 98f,
            intArrayOf(0xff1f2020.toInt(), 0xff333637.toInt(), 0xff54595a.toInt()),
            floatArrayOf(.18f, .70f, 1f), Shader.TileMode.CLAMP)
        private var icon: android.graphics.drawable.Drawable? = null
        private var iconId = 0

        init {
            background = null
            stateListAnimator = null
            isAllCaps = false
            setPadding(0, 0, 0, 0)
        }

        fun legend(label: Int, resource: Int) {
            setText(label)
            if (iconId != resource) {
                icon = context.getDrawable(resource)?.mutate()
                iconId = resource
            }
            invalidate()
        }

        override fun drawableStateChanged() {
            super.drawableStateChanged()
            invalidate()
        }

        override fun onDraw(canvas: Canvas) {
            canvas.save()
            canvas.scale(width / 256f, height / 152f)
            ink.color = if (isFocused) 0xffa0a4a4.toInt() else 0xff666b6c.toInt()
            canvas.drawCircle(128f, 63.3f, 47.6f, ink)
            ink.color = android.graphics.Color.WHITE
            ink.shader = seat
            canvas.drawCircle(128f, 62f, 47f, ink)
            ink.shader = null

            canvas.save()
            if (isPressed) {
                canvas.translate(0f, 3.7f)
                canvas.scale(.947f, .947f, 128f, 62f)
            }
            cap.colorFilter = if (isPressed) pressedShade else null
            cap.setBounds(85, 19, 171, 105)
            cap.draw(canvas)
            val glyphColor = when {
                !isEnabled -> 0xff777c7d.toInt()
                isSelected -> 0xffd3d6d4.toInt()
                else -> 0xffa4a8a7.toInt()
            }
            icon?.apply {
                setTint(glyphColor)
                setBounds(110, 44, 146, 80)
                draw(canvas)
            }
            canvas.restore()

            ink.color = if (isEnabled) 0xffa0a4a4.toInt() else 0xff777c7d.toInt()
            ink.textSize = 24f
            ink.textAlign = Paint.Align.CENTER
            val baseline = 129f - (ink.ascent() + ink.descent()) / 2
            canvas.drawText(text.toString(), 128f, baseline, ink)
            canvas.restore()
        }
    }
}
