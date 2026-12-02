// Licensed under GPLv2 or any later version.
package org.citra.citra_emu.overlay

import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import kotlin.math.roundToInt
import org.citra.citra_emu.NativeLibrary.ButtonType
import org.citra.citra_emu.R

internal class Y700Overlay(private val resources: Resources) {
    private val images = mutableMapOf<Int, Bitmap>()
    private val paint = Paint(Paint.FILTER_BITMAP_FLAG)
    private val shellBounds = Rect()
    private var scale = 1.0

    private fun bitmap(id: Int): Bitmap =
        images.getOrPut(id) { requireNotNull(BitmapFactory.decodeResource(resources, id)) }

    private fun bounds(control: Y700Geometry.Bounds): Rect {
        return Rect(
            shellBounds.left + (control.x * scale).roundToInt(),
            shellBounds.top + (control.y * scale).roundToInt(),
            shellBounds.left + ((control.x + control.width) * scale).roundToInt(),
            shellBounds.top + ((control.y + control.height) * scale).roundToInt()
        )
    }

    fun position(width: Int, height: Int) {
        scale = minOf(width.toDouble() / Y700Geometry.WIDTH, height.toDouble() / Y700Geometry.HEIGHT)
        val shellWidth = (Y700Geometry.WIDTH * scale).roundToInt()
        val shellHeight = (Y700Geometry.HEIGHT * scale).roundToInt()
        val left = (width - shellWidth) / 2
        val top = (height - shellHeight) / 2
        shellBounds.set(left, top, left + shellWidth, top + shellHeight)
    }

    fun drawShell(canvas: Canvas) {
        canvas.drawBitmap(bitmap(R.drawable.graphite_shell), null, shellBounds, paint)
    }

    fun buttons(): List<InputOverlayDrawableButton> = Y700Geometry.buttons.map { spec ->
        val area = bounds(spec.bounds)
        InputOverlayDrawableButton(
            resources, bitmap(spec.normal), bitmap(spec.pressed), spec.id, 255,
            alphaHitTest = spec.id == ButtonType.BUTTON_ZL || spec.id == ButtonType.BUTTON_ZR
        ).apply {
            setBounds(area.left, area.top, area.right, area.bottom)
        }
    }

    fun dpad(): InputOverlayDrawableDpad {
        val area = bounds(Y700Geometry.dpad)
        return InputOverlayDrawableDpad(
            resources,
            bitmap(R.drawable.graphite_dpad_0),
            bitmap(R.drawable.graphite_dpad_1),
            bitmap(R.drawable.graphite_dpad_9),
            ButtonType.DPAD_UP,
            ButtonType.DPAD_DOWN,
            ButtonType.DPAD_LEFT,
            ButtonType.DPAD_RIGHT,
            255,
            directionalBitmaps = mapOf(
                2 to bitmap(R.drawable.graphite_dpad_2),
                3 to bitmap(R.drawable.graphite_dpad_3),
                4 to bitmap(R.drawable.graphite_dpad_4),
                6 to bitmap(R.drawable.graphite_dpad_6),
                8 to bitmap(R.drawable.graphite_dpad_8),
                12 to bitmap(R.drawable.graphite_dpad_12)
            )
        ).apply {
            setBounds(area.left, area.top, area.right, area.bottom)
        }
    }

    fun joysticks(): List<InputOverlayDrawableJoystick> = listOf(
        joystick(Y700Geometry.stick, ButtonType.STICK_LEFT, R.drawable.graphite_stick_ring,
            R.drawable.graphite_stick_up, R.drawable.graphite_stick_down, .312f),
        joystick(Y700Geometry.c, ButtonType.STICK_C, R.drawable.graphite_c_ring,
            R.drawable.graphite_c_up, R.drawable.graphite_c_down, .196f)
    )

    private fun joystick(
        control: Y700Geometry.Bounds, id: Int, ring: Int, up: Int, down: Int, travel: Float
    ): InputOverlayDrawableJoystick {
        val area = bounds(control)
        return InputOverlayDrawableJoystick(
            resources, bitmap(ring), bitmap(up), bitmap(down), area,
            Rect(0, 0, area.width(), area.height()), id, 255,
            travelRatio = travel, fixedCenter = true
        )
    }
}
