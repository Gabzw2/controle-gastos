package br.casal.gastos.mascot

import org.junit.Assert.assertEquals
import org.junit.Test

class MiniJsonTest {
    @Test
    fun miniJsonHandlesEscapesNumbersAndNesting() {
        val v = MiniJson.parse("""{"a":[1,2.5,-3e2,true,false,null],"b":{"c":"x\"yé\n"}}""") as Map<*, *>
        assertEquals(listOf(1.0, 2.5, -300.0, true, false, null), v["a"])
        assertEquals("x\"yé\n", (v["b"] as Map<*, *>)["c"])
    }
}
